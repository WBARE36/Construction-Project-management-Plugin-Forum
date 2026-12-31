# Naming, search and release

## GitHub

The proposed repository name is **construction-project-management-plugins** under **WBARE36**. The brand stays **Intelligent Construction Project Plugins (ICPP)**. The name leads with what a project team is likely to describe. The acronym alone offers less context.

After approval, use the existing repository's Settings page to change its name. Update remotes, profile links, integrations and any Pages configuration. Use [.github/discovery.json](../.github/discovery.json) for the About text, homepage and topics. This metadata file does not change account settings. Keep the original Git history and avoid reusing the retired name.

## Google Search Console

1. Use a site root you control. Add its exact HTTPS URL as a URL-prefix property in [Search Console](https://search.google.com/search-console/). Choose the HTML tag method. Copy only the content value. For a domain property, use Google's DNS verification flow instead.
2. Prepare a static folder with the command below. Replace the example with your own site root and the public verification value issued by Google. Never paste a password, OAuth token or private key. Omit the verification flag if ownership has already been verified another way.
3. After approval, deploy that folder at the chosen site root. Inspect the live canonical URL and verification tag, then click Verify in Search Console. Leave the verification record in place.
4. Submit `sitemap.xml` under Sitemaps. Check the homepage and the three worked examples with URL Inspection. Review indexing coverage, queries and clicks after publication. Avoid publishing duplicate copies across unrelated domains.

```sh
python tools/search_setup.py build/web --site https://example.org/ --verification YOUR_PUBLIC_VERIFICATION_VALUE
```

The prepared export contains a canonical link and description for each indexed page, a homepage with structured data, a crawler policy, a sitemap and an optional text guide for assistants. The static builder only prepares files. Google controls crawling and ranking. AI services choose which sources they retrieve. No metadata file ensures a particular position or citation.

## Release evidence

Keep the original Git history, versioned ZIPs, release checksums and a signed release tag if you have an established signing key. Sign outside the software package and keep private keys under your control. Publish the checksum separately so users can compare their copy. The project metadata and fingerprints can be removed from a modified copy. Never rely on a hidden key.

[GitHub repository renaming](https://docs.github.com/en/repositories/creating-and-managing-repositories/renaming-a-repository) · [Search Console ownership](https://support.google.com/webmasters/answer/9008080) · [Google sitemap guidance](https://developers.google.com/search/docs/crawling-indexing/sitemaps/build-sitemap) · [Google SEO guide](https://developers.google.com/search/docs/fundamentals/seo-starter-guide)
