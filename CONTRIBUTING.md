# Contributing

[Magyar](CONTRIBUTING.hu.md) · [Documentation](docs/README.md) · [Home](README.md)

Bug reports, hardware feedback and natural-language improvements are welcome. This is a community plugin for the Omarchy Quickshell host; distinguish a plugin issue from an Omarchy or driver issue using the [compatibility guide](docs/COMPATIBILITY.md).

## Report a problem

Use the repository's [Issues](https://github.com/xhosting-official/omarchy-system-monitor/issues). Include version numbers, hardware type, the feature involved, reproduction steps and expected/observed behavior. A short reviewed panel-only screenshot or video can help. Do not include passwords, account tokens, personal paths, IP addresses, complete configurations or raw system logs. Report security issues privately as described in [Security](SECURITY.md).

## Propose a change

Use a separate development checkout rather than editing the installed Git-managed plugin. Describe the user-visible change and the validation performed. Keep ordinary monitoring read-only; do not broaden privilege, add background uploads or relax thermal ceilings as an incidental change. Privileged helpers remain protected installed copies, updated only through explicit administrator-approved setup.

Use a GitHub no-reply author email: the publication check rejects personal/non-no-reply author metadata. Contributions are under the project's [MIT license](LICENSE). Disclose AI-assisted work consistently with the [existing provenance statement](AI_DISCLOSURE.md).

## Translations and documentation

Interface text belongs to this app's own catalogs. Preserve placeholders, base-language fallback and RTL behavior. Add every new key to all bundled catalogs and verify the layout; automated coverage cannot replace native-speaker review.

Current guides have separate English and Hungarian pages with prominent language switches and a localized documentation/home link. Update both versions together. Keep release notes in complete Magyar and English sections; historical release notes describe their original version. Update tests when public setup flags, feature availability or navigation changes.

## Checks

See [Verification](docs/TESTING.md) for all commands. Run Python and JavaScript tests, documentation and privacy checks. UI changes also need native QML/navigation checks and the visual matrix on Omarchy. Hardware-changing tests are explicit manual exercises outside CI; they must restore the prior target and saved state. Do not run them on someone else's machine without authorization.
