# Plugin catalog — review-only foundation

Reference: [SDK source at Core v1.1.0](https://github.com/vibress/vibress/blob/v1.1.0/packages/plugin-sdk/src/index.ts) and [trusted-code model](https://github.com/vibress/vibress/blob/v1.1.0/docs/08-plugins/plugin-system.md). The SDK package is private, version 1.1.0; its actual API constant is 1.0.0. Use the actual dot-delimited capability registry, not older examples with colon-delimited names. Registry membership is not proof a capability is implemented or safely enforced.

V1 is trusted bundled code, not an uploadable plugin marketplace. No runtime npm installation, remote code loading, sandbox claim, or independent SDK publication. Core owns manifest validation, execution, secrets and permissions. Only public SDK imports are allowed. Do not submit secrets or production data.

Catalog candidates bind ID/version, source revision, archive digest, declared capabilities, license and review evidence to the selected Core revision. All eight gates must be recorded: source rights, SDK boundary, least privilege, secrets, publication isolation, lifecycle and failure paths, supply chain, and operator review. Record actual commands, environments, exact digests, negative tests, limitations and reviewer decisions in retained reports. Hash each report; independently review its bytes and authenticity. The linter does not inspect package bytes, verify signatures, authorize a plugin or enforce runtime permissions. The catalog starts empty. No plugin is approved.

Run `python3 -B scripts/check_catalog.py` and `python3 -B -m unittest discover -s tests -v`. Review actual install/activation, permission denials, cross-publication isolation, secret redaction, retries, duplicate events, deactivation, upgrades and rollback in disposable Core environments before any distribution.

## العربية

الكتالوج للمراجعة فقط. إصدار حزمة SDK هو 1.1.0 بينما عقد التشغيل 1.0.0.
استخدم الصلاحيات الفعلية في المصدر، ولا تعتبر إعلان الصلاحية دليلًا على تنفيذها.
لا يسمح هذا المستودع بتحميل كود خارجي أو تثبيت npm وقت التشغيل. تبقى إدارة
الإضافات والأسرار والصلاحيات في Core. وثّق المصدر والبصمة والترخيص والأدلة،
واختبر العزل والفشل والتحديث قبل أي اعتماد. نجاح الفحص البنيوي لا يمنح إذن نشر.
