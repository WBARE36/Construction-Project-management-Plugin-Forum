# Release checklist

## Check the source

1. Update the project changelog, citation and all three manifest versions for each affected plugin. Keep the website version and six download links aligned.
2. Review rights for any added code, assets, data or third-party material. Document exceptions before distribution. Use fictional project records throughout.
3. Compare the workflow catalogue and markup with the skill instructions. Update the sample project and expected outputs when behaviour changes.
4. Rebuild the website mirrors from the approved source and run the checks from the repository root.

```sh
python tools/site.py --refresh
python tools/site.py
python -B -m unittest discover -s tests -v
python icpp.py demo
python tools/package.py
```

The refresh step replaces the generated downloads, checksum file, sample report and static artwork in docs. It does not change GitHub. Review the diff. After version changes, remove obsolete archives from docs/downloads when you confirm they have been superseded. The checker flags unexpected files. Use a new output directory if dist already exists.

## Review distribution

Check the plugin manifests and inspect each archive. Test local marketplace discovery in a clean profile. Record actual host versions and distinguish structural tests from a successful installation. Check the report totals against the fictional source rows.

The public website uses the docs folder. For GitHub Pages choose the main branch and /docs. Keep the site focused on the open-source project and its examples. Review the website and collaboration links after publication.

## Approve a release

The maintainer reviews the proposed version, signs off the changelog and selects the release commit. Attach the six ZIPs and SHA256SUMS produced by the same build. Keep released tags immutable. Publish corrections under a new version.

The repository name, website, suggested About description and topics are recorded in [discovery settings](../.github/discovery.json). Apply the approved wording and topics in GitHub. The file itself does not change GitHub settings.

## Studio release

Run the full suite with the packages in requirements.txt and English Tesseract installed. Run python tools/studio_bundle.py docs/ICPP-Studio.zip and update docs/ICPP-Studio.sha256 from those bytes. Check the assembled plugin from an empty folder. Keep project files outside it. The [search guide](discovery.md) explains the private-to-public handoff.
