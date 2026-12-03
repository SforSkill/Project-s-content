//! Integrity manifest of Project-s-content: every shipped file with its size,
//! SHA-256 and the components that need it. The client and the server compare
//! it with what they load; releases embed it.

use serde::{Deserialize, Serialize};
use sha2::{Digest, Sha256};
use std::collections::BTreeMap;
use std::path::Path;

pub const MANIFEST_PATH: &str = "manifests/content.toml";
pub const FORMAT: u32 = 1;
/// Directories that make up the content, relative to the repository root.
pub const CONTENT_DIRS: [&str; 2] = ["configs", "maps"];
/// Cosmetic directories, walked recursively and shipped to the client only
/// (binary files: hashed byte for byte, no line-ending normalisation).
pub const CLIENT_DIRS: [&str; 5] = [
    "assets",
    "catalog",
    "licenses",
    "maps/dressing",
    "maps/thumbs",
];

#[derive(Debug, Clone, Copy, PartialEq, Eq, PartialOrd, Ord, Serialize, Deserialize)]
#[serde(rename_all = "lowercase")]
pub enum Target {
    Client,
    Server,
}

#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
pub struct FileEntry {
    pub size: u64,
    pub sha256: String,
    pub targets: Vec<Target>,
}

#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
pub struct Manifest {
    pub format: u32,
    pub version: String,
    /// `GameData::fingerprint()`: client and server must report the same value.
    pub data_fingerprint: String,
    pub files: BTreeMap<String, FileEntry>,
}

/// Components that load a file. Everything shipped today is gameplay data
/// (collisions, rules, weapons) read by both; cosmetic-only assets will be
/// tagged `client` so servers skip them.
fn targets_for(_path: &str) -> Vec<Target> {
    vec![Target::Client, Target::Server]
}

/// Every regular file under `dir` (recursive, sorted), as `/`-separated paths relative to `root`.
fn walk(root: &Path, dir: &str, out: &mut Vec<String>) -> Result<(), String> {
    let mut entries: Vec<_> = std::fs::read_dir(root.join(dir))
        .map_err(|e| format!("{dir}: {e}"))?
        .filter_map(Result::ok)
        .map(|e| e.path())
        .collect();
    entries.sort();
    for path in entries {
        let name = path
            .file_name()
            .and_then(|n| n.to_str())
            .ok_or("non UTF-8 file name")?;
        // `local/` : clips Mixamo récupérés par l'utilisateur (docs/mixamo.md), jamais versionnés ni dans le manifeste.
        if name.starts_with('.') || name == "local" {
            continue;
        }
        let rel = format!("{dir}/{name}");
        if path.is_dir() {
            walk(root, &rel, out)?;
        } else if path.is_file() {
            out.push(rel);
        }
    }
    Ok(())
}

pub fn build(root: &Path, version: &str) -> Result<Manifest, String> {
    let data = ps_sim::GameData::load(root)?;
    let mut files = BTreeMap::new();
    for dir in CONTENT_DIRS {
        let mut entries: Vec<_> = std::fs::read_dir(root.join(dir))
            .map_err(|e| format!("{dir}: {e}"))?
            .filter_map(Result::ok)
            .map(|e| e.path())
            .filter(|p| p.is_file())
            .collect();
        entries.sort();
        for path in entries {
            let name = path
                .file_name()
                .and_then(|n| n.to_str())
                .ok_or("non UTF-8 file name")?;
            if name.starts_with("local") {
                continue;
            }
            let bytes = std::fs::read(&path).map_err(|e| format!("{}: {e}", path.display()))?;
            let rel = format!("{dir}/{name}");
            let bytes = normalize(&bytes);
            files.insert(
                rel.clone(),
                FileEntry {
                    size: bytes.len() as u64,
                    sha256: hex(&Sha256::digest(&bytes)),
                    targets: targets_for(&rel),
                },
            );
        }
    }
    for dir in CLIENT_DIRS {
        if !root.join(dir).is_dir() {
            continue;
        }
        let mut rels = Vec::new();
        walk(root, dir, &mut rels)?;
        for rel in rels {
            let bytes = std::fs::read(root.join(&rel)).map_err(|e| format!("{rel}: {e}"))?;
            files.insert(
                rel,
                FileEntry {
                    size: bytes.len() as u64,
                    sha256: hex(&Sha256::digest(&bytes)),
                    targets: vec![Target::Client],
                },
            );
        }
    }
    Ok(Manifest {
        format: FORMAT,
        version: version.to_string(),
        data_fingerprint: format!("{:016x}", data.fingerprint()),
        files,
    })
}

/// Hashes are computed on LF line endings so a Windows checkout gives the same manifest.
fn normalize(bytes: &[u8]) -> Vec<u8> {
    let mut out = Vec::with_capacity(bytes.len());
    let mut i = 0;
    while i < bytes.len() {
        if bytes[i] == b'\r' && bytes.get(i + 1) == Some(&b'\n') {
            i += 1;
            continue;
        }
        out.push(bytes[i]);
        i += 1;
    }
    out
}

fn hex(bytes: &[u8]) -> String {
    bytes.iter().map(|b| format!("{b:02x}")).collect()
}

pub fn read(root: &Path) -> Result<Manifest, String> {
    let text = std::fs::read_to_string(root.join(MANIFEST_PATH))
        .map_err(|e| format!("{MANIFEST_PATH}: {e}"))?;
    toml::from_str(&text).map_err(|e| format!("{MANIFEST_PATH}: {e}"))
}

pub fn to_toml(m: &Manifest) -> String {
    toml::to_string_pretty(m).expect("manifest is plain data")
}

/// Differences between the manifest on disk and the content, empty when up to date.
pub fn diff(expected: &Manifest, actual: &Manifest) -> Vec<String> {
    let mut out = Vec::new();
    if expected.format != actual.format {
        out.push(format!("format {} != {}", expected.format, actual.format));
    }
    if expected.data_fingerprint != actual.data_fingerprint {
        out.push(format!(
            "data_fingerprint {} != {}",
            expected.data_fingerprint, actual.data_fingerprint
        ));
    }
    for (path, e) in &expected.files {
        match actual.files.get(path) {
            None => out.push(format!("{path}: missing")),
            Some(a) if a != e => out.push(format!("{path}: changed")),
            Some(_) => {}
        }
    }
    for path in actual
        .files
        .keys()
        .filter(|p| !expected.files.contains_key(*p))
    {
        out.push(format!("{path}: not in manifest"));
    }
    out
}

#[derive(Deserialize)]
struct Catalog {
    #[serde(default)]
    asset: Vec<CatalogAsset>,
}

#[derive(Deserialize)]
struct CatalogAsset {
    id: String,
    path: String,
    source: String,
    sha256: String,
}

#[derive(Deserialize)]
struct Sources {
    #[serde(flatten)]
    packs: BTreeMap<String, Source>,
}

#[derive(Deserialize)]
struct Source {
    license: String,
    #[serde(default)]
    redistribution: bool,
}

/// License id of assets created for Projet S (Creative Factory), covered by the repository
/// `LICENSE`; `licenses/<source>.txt` holds a copy of it.
pub const FIRST_PARTY_LICENSE: &str = "LicenseRef-Projet-S";

/// Checks `catalog/assets.toml`: each entry points to an existing GLB with the
/// right SHA-256 and to a redistributable license source. Returns the number of
/// entries (0 when there is no catalog yet).
pub fn check_catalog(root: &Path) -> Result<usize, String> {
    let cat_path = root.join("catalog/assets.toml");
    if !cat_path.is_file() {
        return Ok(0);
    }
    let text = std::fs::read_to_string(&cat_path).map_err(|e| format!("catalog: {e}"))?;
    let catalog: Catalog = toml::from_str(&text).map_err(|e| format!("catalog: {e}"))?;
    let src_text = std::fs::read_to_string(root.join("licenses/ASSET_SOURCES.toml"))
        .map_err(|e| format!("licenses/ASSET_SOURCES.toml: {e}"))?;
    let sources: Sources =
        toml::from_str(&src_text).map_err(|e| format!("ASSET_SOURCES.toml: {e}"))?;
    let mut ids = std::collections::BTreeSet::new();
    for a in &catalog.asset {
        if !ids.insert(a.id.as_str()) {
            return Err(format!("{}: duplicate id", a.id));
        }
        if !a.path.ends_with(".glb") {
            return Err(format!("{}: {} is not a GLB", a.id, a.path));
        }
        let bytes =
            std::fs::read(root.join(&a.path)).map_err(|e| format!("{}: {}: {e}", a.id, a.path))?;
        if hex(&Sha256::digest(&bytes)) != a.sha256 {
            return Err(format!("{}: sha256 mismatch for {}", a.id, a.path));
        }
        let src = sources
            .packs
            .get(&a.source)
            .ok_or_else(|| format!("{}: unknown source {}", a.id, a.source))?;
        // CC0 / CC-BY third-party packs, or first-party creations under the repository LICENSE.
        let compatible = src.license == "CC0-1.0"
            || src.license.starts_with("CC-BY")
            || src.license == FIRST_PARTY_LICENSE;
        if !src.redistribution || !compatible {
            return Err(format!(
                "{}: source {} is not redistributable",
                a.id, a.source
            ));
        }
        if !root.join(format!("licenses/{}.txt", a.source)).is_file() {
            return Err(format!("{}: licenses/{}.txt missing", a.id, a.source));
        }
    }
    Ok(catalog.asset.len())
}
