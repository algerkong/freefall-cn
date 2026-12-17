import Foundation

/// The interface language chosen by the user (Settings > General).
public enum AppLanguage: String, CaseIterable, Codable, Sendable {
    /// Follow the system's preferred language (Chinese -> zh-Hans, everything else -> English).
    case system
    case zhHans = "zh-Hans"
    case en

    /// The language code, or nil when following the system.
    public var code: String? {
        switch self {
        case .system: return nil
        case .zhHans: return "zh-Hans"
        case .en: return "en"
        }
    }
}

/// Translation layer for the app's and client's user-facing text.
///
/// English source text is the lookup key: the Chinese table lives in
/// `Resources/zh-Hans.lproj/Localizable.strings` (copied into the app bundle
/// by `bundle.sh`). A missing key, a missing table or an English language all
/// return the English key, so upstream wording changes never break the app.
///
/// SwiftUI literals (`Text("...")`, `Button("...")`, ...) are localized by
/// SwiftUI itself through the same `Localizable.strings` table and the
/// `.environment(\.locale, ...)` set on the root views. Non-SwiftUI strings
/// (AppState messages, AppKit menus, FreefallClient status text) call
/// `L10n.t("English source")`.
public enum L10n {
    /// UserDefaults key for the saved `AppLanguage` raw value.
    public static let defaultsKey = "language"

    /// The language in use. AppState keeps this in sync with its saved setting.
    public static var language: AppLanguage = .system

    private static let lock = NSLock()
    private static var cachedTable: [String: String]?
    private static var cachedTableCode: String?

    /// "zh-Hans" or "en": the concrete language for the current choice.
    public static var resolvedCode: String {
        resolvedCode(for: language)
    }

    /// The locale for SwiftUI's environment: makes `Text("...")` look up the
    /// matching `.lproj` table.
    public static var locale: Locale {
        Locale(identifier: resolvedCode)
    }

    /// The value passed to the Python brain so its messages match the app.
    public static var brainEnvironmentValue: String {
        resolvedCode
    }

    /// Resolve a language choice to "zh-Hans" or "en".
    public static func resolvedCode(for language: AppLanguage) -> String {
        switch language {
        case .zhHans: return "zh-Hans"
        case .en: return "en"
        case .system:
            let system = systemCode()
            // Without the app bundle's zh-Hans.lproj (unit tests, tools outside
            // the app) there is no Chinese table, so follow the system in English.
            if system == "zh-Hans" && table(for: "zh-Hans") == nil { return "en" }
            return system
        }
    }

    /// The SwiftUI locale for a language choice.
    public static func locale(for language: AppLanguage) -> Locale {
        Locale(identifier: resolvedCode(for: language))
    }

    /// Normalize a locale tag: `zh`, `zh-CN`, `zh_CN.UTF-8`, `zh-Hans` -> "zh-Hans";
    /// anything else -> "en".
    public static func normalizeLanguage(_ raw: String) -> String {
        let language = shortCode(raw)
        if language == "zh" || language.hasPrefix("zh-") { return "zh-Hans" }
        return "en"
    }

    /// The system's preferred language as "zh-Hans" or "en". The first
    /// supported language in the preference list wins.
    public static func systemCode(preferred: [String] = Locale.preferredLanguages) -> String {
        for tag in preferred {
            let language = shortCode(tag)
            if language == "zh" || language.hasPrefix("zh-") { return "zh-Hans" }
            if language == "en" || language.hasPrefix("en-") { return "en" }
        }
        return "en"
    }

    private static func shortCode(_ raw: String) -> String {
        let value = raw.trimmingCharacters(in: .whitespacesAndNewlines)
            .lowercased()
            .replacingOccurrences(of: "_", with: "-")
        return value.split(separator: ".").first.map(String.init) ?? ""
    }

    /// The lookup table for "zh-Hans", or nil for English / when the resource
    /// is not in this bundle (tests, command-line tools outside the app).
    public static func table(for code: String) -> [String: String]? {
        guard code == "zh-Hans" else { return nil }
        lock.lock()
        defer { lock.unlock() }
        if cachedTableCode == code, let cachedTable { return cachedTable }
        var candidates: [URL] = []
        if let res = Bundle.main.resourceURL {
            candidates.append(res.appendingPathComponent("zh-Hans.lproj/Localizable.strings"))
        }
        candidates.append(
            Bundle.main.bundleURL.appendingPathComponent("Contents/Resources/zh-Hans.lproj/Localizable.strings")
        )
        for url in candidates where FileManager.default.fileExists(atPath: url.path) {
            if let dict = NSDictionary(contentsOf: url) as? [String: String] {
                cachedTable = dict
                cachedTableCode = code
                return dict
            }
        }
        return nil
    }

    /// Translate `key` for the current language. Unknown keys (and English)
    /// return the key unchanged.
    public static func string(_ key: String) -> String {
        let code = resolvedCode
        guard code == "zh-Hans", let table = table(for: code) else { return key }
        return table[key] ?? key
    }

    /// Translate `key` for an explicit language (used by tests and callers
    /// that need a specific language).
    public static func string(_ key: String, language: AppLanguage) -> String {
        let code = resolvedCode(for: language)
        guard code == "zh-Hans", let table = table(for: code) else { return key }
        return table[key] ?? key
    }

    /// Translate `key` and fill its `%@`/`%d` placeholders with `args`.
    public static func t(_ key: String, _ args: CVarArg...) -> String {
        let format = string(key)
        guard !args.isEmpty else { return format }
        return String(format: format, arguments: args)
    }
}
