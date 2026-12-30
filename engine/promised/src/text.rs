// SPDX-License-Identifier: AGPL-3.0-or-later
// Copyright (C) 2026 Samuel Sáez López

//! How each thing is written in the list.

use proc_macro2::Span;
use syn::spanned::Spanned;
use syn::{Attribute, Expr, ExprLit, Fields, Generics, Lit, Meta, Signature, Visibility};

/// The code of `what` as it is written, on one line.
pub(crate) fn code(what: &impl Spanned) -> String {
    one_line(&what.span().source_text().unwrap_or_default())
}

fn one_line(text: &str) -> String {
    text.split_whitespace().collect::<Vec<_>>().join(" ")
}

/// A function: from its name to what it gives, and its errors if it has them.
pub(crate) fn function(signature: &Signature, attributes: &[Attribute]) -> Result<String, String> {
    let name = &signature.ident;
    let fallible = code(&signature.output).contains("Result<");
    let errors = errors(attributes);
    if fallible && errors.is_none() {
        return Err(format!("{name} gives errors and its documentation has no \"# Errors\""));
    }
    let whole = code(signature);
    let (before, after) =
        whole.split_once(&format!("fn {name}")).ok_or(format!("{name} is written in a way not read"))?;
    let errors = errors.filter(|_| fallible).map(|said| format!("\nErrors: {said}")).unwrap_or_default();
    Ok(format!("{before}fn{}{errors}", after.replace("( ", "(").replace(", )", ")")))
}

/// What the part "# Errors" of a documentation says.
fn errors(attributes: &[Attribute]) -> Option<String> {
    let lines: Vec<String> = attributes.iter().filter_map(documentation).collect();
    let from = lines.iter().position(|line| line.trim() == "# Errors")? + 1;
    let said: Vec<&str> =
        lines[from..].iter().map(|line| line.trim()).take_while(|line| !line.starts_with('#')).collect();
    Some(one_line(&said.join(" ")))
}

fn documentation(attribute: &Attribute) -> Option<String> {
    match &attribute.meta {
        Meta::NameValue(said) if said.path.is_ident("doc") => match &said.value {
            Expr::Lit(ExprLit { lit: Lit::Str(line), .. }) => Some(line.value()),
            _ => None,
        },
        _ => None,
    }
}

/// The fields that can be seen, and `..` if there are others. In a variant all
/// of them can.
pub(crate) fn fields(fields: &Fields, all: bool) -> String {
    let seen: Vec<String> = fields
        .iter()
        .filter(|field| all || matches!(field.vis, Visibility::Public(_)))
        .map(|field| match &field.ident {
            Some(name) => format!("{name}: {}", code(&field.ty)),
            None => code(&field.ty),
        })
        .chain((!all && fields.iter().any(|field| !matches!(field.vis, Visibility::Public(_)))).then(|| "..".into()))
        .collect();
    match fields {
        Fields::Named(_) => format!(" {{ {} }}", seen.join(", ")),
        Fields::Unnamed(_) => format!("({})", seen.join(", ")),
        Fields::Unit => String::new(),
    }
}

/// What a type or a trait leaves open, and its conditions.
pub(crate) fn generics(generics: &Generics) -> String {
    let conditions = generics.where_clause.as_ref().map(|clause| format!(" {}", code(clause)));
    format!("{}{}", code(generics), conditions.unwrap_or_default())
}

/// Where something is, to say it.
pub(crate) fn line(span: Span) -> usize {
    span.start().line
}
