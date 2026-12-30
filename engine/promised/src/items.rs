// SPDX-License-Identifier: AGPL-3.0-or-later
// Copyright (C) 2026 Samuel Sáez López

//! What can be reached from outside a piece.

use crate::text::{code, fields, function, generics, line};
use std::collections::{BTreeMap, BTreeSet};
use std::fs;
use std::path::{Path, PathBuf};
use syn::spanned::Spanned;
use syn::{Attribute, ImplItem, Item, ItemMod, TraitItem, Type, UseTree, Visibility};

/// Each thing it offers: its name, in full, and what it is.
type Offered = BTreeMap<String, String>;

/// A module: its code, and the folder where the ones inside it are.
struct Module {
    items: Vec<Item>,
    inside: PathBuf,
}

/// What the piece in `folder` offers.
pub(crate) fn of(folder: &Path) -> Result<Offered, String> {
    let manifest = fs::read_to_string(folder.join("Cargo.toml")).map_err(|error| error.to_string())?;
    let named = manifest.lines().find_map(|line| line.strip_prefix("name = \""));
    let name = named.and_then(|rest| rest.split('"').next()).ok_or("its Cargo.toml has no name")?.replace('-', "_");
    let root = Module::read(&folder.join("src/lib.rs"), folder.join("src"))?;

    let mut found = Offered::new();
    let mut types = BTreeMap::new();
    root.offer(&name, &mut found, &mut types)?;
    let mut said = BTreeMap::new();
    root.implementations(&types, &mut said, &mut found)?;
    for (name, traits) in said {
        if let Some(what) = found.get_mut(&name) {
            what.push_str(&format!(" is {}", traits.into_iter().collect::<Vec<_>>().join(", ")));
        }
    }
    root.macros(&name, &mut found)?;
    Ok(found)
}

fn public(visibility: &Visibility) -> bool {
    matches!(visibility, Visibility::Public(_))
}

fn marked(attributes: &[Attribute], name: &str) -> bool {
    attributes.iter().any(|attribute| attribute.path().is_ident(name))
}

impl Module {
    fn read(file: &Path, inside: PathBuf) -> Result<Self, String> {
        let text = fs::read_to_string(file).map_err(|error| format!("{}: {error}", file.display()))?;
        let items = syn::parse_file(&text).map_err(|error| format!("{}: {error}", file.display()))?.items;
        Ok(Self { items, inside })
    }

    /// The module `declared` in this one, wherever its code is.
    fn child(&self, declared: &ItemMod) -> Result<Self, String> {
        let name = declared.ident.to_string();
        let inside = self.inside.join(&name);
        if let Some((_, items)) = &declared.content {
            return Ok(Self { items: items.clone(), inside });
        }
        if marked(&declared.attrs, "path") {
            return Err(format!("the module {name} says where its file is, and that is not read"));
        }
        let beside = self.inside.join(format!("{name}.rs"));
        let file = if beside.is_file() { beside } else { inside.join("mod.rs") };
        Self::read(&file, inside)
    }

    fn children(&self) -> Result<Vec<(String, Self)>, String> {
        let declared = self.items.iter().filter_map(|item| match item {
            Item::Mod(one) if !marked(&one.attrs, "cfg") => Some(one),
            _ => None,
        });
        declared.map(|one| Ok((one.ident.to_string(), self.child(one)?))).collect()
    }

    /// Everything public in this module, with `at` before its name. In `types`,
    /// the name by which each type is known outside.
    fn offer(&self, at: &str, found: &mut Offered, types: &mut BTreeMap<String, String>) -> Result<(), String> {
        for item in &self.items {
            match item {
                Item::Use(one) if public(&one.vis) => {
                    for (path, name) in paths(&one.tree)? {
                        self.offer_from(&path, &name, at, found, types)?;
                    }
                }
                Item::Mod(one) if public(&one.vis) => {
                    self.child(one)?.offer(&format!("{at}::{}", one.ident), found, types)?;
                }
                _ => {
                    if let Some((name, what)) = said(item)? {
                        if matches!(item, Item::Struct(_) | Item::Enum(_)) {
                            types.insert(name.clone(), format!("{at}::{name}"));
                        }
                        found.insert(format!("{at}::{name}"), what);
                    }
                }
            }
        }
        Ok(())
    }

    /// What `pub use path` brings: something of a module of this piece.
    fn offer_from(
        &self,
        path: &[String],
        name: &str,
        at: &str,
        found: &mut Offered,
        types: &mut BTreeMap<String, String>,
    ) -> Result<(), String> {
        let written = path.join("::");
        let (first, rest) = path.split_first().ok_or("an empty use")?;
        let child = self.children()?.into_iter().find(|(child, _)| child == first);
        let (Some((_, module)), [wanted]) = (child, rest) else {
            return Err(format!("\"pub use {written}\" is not of a module of this one, and that is not read"));
        };
        for item in &module.items {
            if let Some((own, what)) = said(item)? {
                if own == *wanted {
                    if matches!(item, Item::Struct(_) | Item::Enum(_)) {
                        types.insert(own, format!("{at}::{name}"));
                    }
                    found.insert(format!("{at}::{name}"), what);
                    return Ok(());
                }
            }
        }
        Err(format!("\"pub use {written}\": it is not found"))
    }

    /// The methods of the `types` that are offered, and the traits they have.
    fn implementations(
        &self,
        types: &BTreeMap<String, String>,
        traits: &mut BTreeMap<String, BTreeSet<String>>,
        found: &mut Offered,
    ) -> Result<(), String> {
        for item in &self.items {
            let (name, attributes) = match item {
                Item::Struct(one) => (one.ident.to_string(), &one.attrs),
                Item::Enum(one) => (one.ident.to_string(), &one.attrs),
                Item::Impl(one) => {
                    let Type::Path(whose) = &*one.self_ty else { continue };
                    let Some(own) = whose.path.segments.last().map(|part| part.ident.to_string()) else { continue };
                    let Some(name) = types.get(&own) else { continue };
                    if let Some((_, what, _)) = &one.trait_ {
                        traits.entry(name.clone()).or_default().insert(code(what));
                        continue;
                    }
                    for inside in &one.items {
                        match inside {
                            ImplItem::Fn(method) if public(&method.vis) => {
                                let what = function(&method.sig, &method.attrs)?;
                                found.insert(format!("{name}::{}", method.sig.ident), what);
                            }
                            ImplItem::Const(one) if public(&one.vis) => {
                                found.insert(format!("{name}::{}", one.ident), format!("const {}", code(&one.ty)));
                            }
                            _ => {}
                        }
                    }
                    continue;
                }
                _ => continue,
            };
            let Some(name) = types.get(&name) else { continue };
            for attribute in attributes.iter().filter(|one| one.path().is_ident("derive")) {
                attribute
                    .parse_nested_meta(|one| {
                        traits.entry(name.clone()).or_default().insert(code(&one.path));
                        Ok(())
                    })
                    .map_err(|error| error.to_string())?;
            }
        }
        for (_, child) in self.children()? {
            child.implementations(types, traits, found)?;
        }
        Ok(())
    }

    /// The macros it exports, which are always at the root of the piece.
    fn macros(&self, root: &str, found: &mut Offered) -> Result<(), String> {
        for item in &self.items {
            if let Item::Macro(one) = item {
                if let (Some(name), true) = (&one.ident, marked(&one.attrs, "macro_export")) {
                    let rules = code(&one.mac.tokens);
                    let takes = rules.split("=>").next().unwrap_or_default().trim().to_string();
                    found.insert(format!("{root}::{name}!"), format!("macro {takes}"));
                }
            }
        }
        for (_, child) in self.children()? {
            child.macros(root, found)?;
        }
        Ok(())
    }
}

/// The name of a public thing and what it is, or nothing if it is not public.
fn said(item: &Item) -> Result<Option<(String, String)>, String> {
    let (visibility, name, what) = match item {
        Item::Fn(one) => {
            if !public(&one.vis) {
                return Ok(None);
            }
            (&one.vis, &one.sig.ident, function(&one.sig, &one.attrs)?)
        }
        Item::Struct(one) => {
            (&one.vis, &one.ident, format!("struct{}{}", generics(&one.generics), fields(&one.fields, false)))
        }
        Item::Enum(one) => {
            let variants: Vec<String> = one
                .variants
                .iter()
                .map(|variant| format!("{}{}", variant.ident, fields(&variant.fields, true)))
                .collect();
            (&one.vis, &one.ident, format!("enum{} {{ {} }}", generics(&one.generics), variants.join(", ")))
        }
        Item::Const(one) => (&one.vis, &one.ident, format!("const {}", code(&one.ty))),
        Item::Static(one) => (&one.vis, &one.ident, format!("static {}", code(&one.ty))),
        Item::Type(one) => (&one.vis, &one.ident, format!("type {}", code(&one.ty))),
        Item::Trait(one) => {
            if !public(&one.vis) {
                return Ok(None);
            }
            let mut inside = Vec::new();
            for item in &one.items {
                match item {
                    TraitItem::Fn(method) => {
                        inside.push(format!("{}: {}", method.sig.ident, function(&method.sig, &method.attrs)?));
                    }
                    other => inside.push(code(other)),
                }
            }
            (&one.vis, &one.ident, format!("trait{} {{ {} }}", generics(&one.generics), inside.join("; ")))
        }
        Item::Impl(_) | Item::Mod(_) | Item::Macro(_) => return Ok(None),
        Item::Use(_) => return Ok(None),
        other => {
            let written = code(other);
            return if written.starts_with("pub") {
                Err(format!("line {}: a way of offering something that is not read: {written}", line(other.span())))
            } else {
                Ok(None)
            };
        }
    };
    Ok(public(visibility).then(|| (name.to_string(), what)))
}

/// Each path that a `use` brings, and the name it gets.
fn paths(tree: &UseTree) -> Result<Vec<(Vec<String>, String)>, String> {
    Ok(match tree {
        UseTree::Path(one) => {
            let mut all = paths(&one.tree)?;
            if one.ident != "self" {
                for (path, _) in &mut all {
                    path.insert(0, one.ident.to_string());
                }
            }
            all
        }
        UseTree::Name(one) => vec![(vec![one.ident.to_string()], one.ident.to_string())],
        UseTree::Rename(one) => vec![(vec![one.ident.to_string()], one.rename.to_string())],
        UseTree::Group(one) => one.items.iter().map(paths).collect::<Result<Vec<_>, _>>()?.concat(),
        UseTree::Glob(_) => return Err("\"pub use ...::*\" does not say what it offers".into()),
    })
}
