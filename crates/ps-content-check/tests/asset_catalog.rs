//! Every catalog entry points to an existing GLB with the right hash and a redistributable source.

use std::path::Path;

#[test]
fn catalog_entries_match_files_and_licenses() {
    let root = Path::new(env!("CARGO_MANIFEST_DIR")).join("../..");
    let n = ps_content_check::check_catalog(&root).unwrap_or_else(|e| panic!("{e}"));
    println!("{n} catalog entries checked");
}
