import Foundation
import Testing
@testable import FreefallCore

@Suite struct L10nTests {
    @Test func normalizesChineseLocales() {
        for raw in ["zh", "zh-CN", "zh_CN.UTF-8", "zh-Hans", "zh-Hans-CN", "zh-TW"] {
            #expect(L10n.normalizeLanguage(raw) == "zh-Hans", "\(raw)")
        }
        for raw in ["en", "en_US.UTF-8", "fr", "C", "POSIX", "", "  "] {
            #expect(L10n.normalizeLanguage(raw) == "en", "\(raw)")
        }
    }

    @Test func systemLanguagePicksTheFirstSupportedPreference() {
        #expect(L10n.systemCode(preferred: []) == "en")
        #expect(L10n.systemCode(preferred: ["zh-Hans-CN"]) == "zh-Hans")
        #expect(L10n.systemCode(preferred: ["zh_CN"]) == "zh-Hans")
        #expect(L10n.systemCode(preferred: ["en-US"]) == "en")
        #expect(L10n.systemCode(preferred: ["fr-FR", "zh-Hans-CN"]) == "zh-Hans")
        #expect(L10n.systemCode(preferred: ["fr-FR", "de-DE"]) == "en")
    }

    @Test func languageChoicesResolveToCodesAndLocales() {
        #expect(AppLanguage.zhHans.code == "zh-Hans")
        #expect(AppLanguage.en.code == "en")
        #expect(AppLanguage.system.code == nil)
        #expect(L10n.resolvedCode(for: .zhHans) == "zh-Hans")
        #expect(L10n.resolvedCode(for: .en) == "en")
        #expect(L10n.locale(for: .zhHans).identifier == "zh-Hans")
        #expect(L10n.locale(for: .en).identifier == "en")
    }

    @Test func unknownKeysAndEnglishStayEnglish() {
        #expect(L10n.string("a key upstream added later", language: .en) == "a key upstream added later")
        #expect(L10n.string("a key upstream added later", language: .zhHans) == "a key upstream added later")
    }

    @Test func bundleIsOnlyChinese() {
        #expect(L10n.table(for: "en") == nil)
    }

    /// The Chinese table must exist, be non-empty, and every value a String;
    /// keys are the English source text and must not be empty.
    @Test func chineseTableIsWellFormed() throws {
        // #filePath is app/Tests/FreefallCoreTests/L10nTests.swift -> app is 3 up
        let appDir = URL(fileURLWithPath: #filePath)
            .deletingLastPathComponent()
            .deletingLastPathComponent()
            .deletingLastPathComponent()
        let url = appDir.appendingPathComponent("Resources/zh-Hans.lproj/Localizable.strings")
        let data = try Data(contentsOf: url)
        let dict = try #require(NSDictionary(contentsOf: url) as? [String: String])
        #expect(!data.isEmpty)
        #expect(!dict.isEmpty)
        for (key, value) in dict {
            #expect(!key.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty)
            #expect(!value.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty)
        }
    }

    @Test func infoPlistStringsExist() throws {
        let appDir = URL(fileURLWithPath: #filePath)
            .deletingLastPathComponent()
            .deletingLastPathComponent()
            .deletingLastPathComponent()
        let infoURL = appDir.appendingPathComponent("Resources/zh-Hans.lproj/InfoPlist.strings")
        let dict = try #require(NSDictionary(contentsOf: infoURL) as? [String: String])
        #expect(dict["NSMicrophoneUsageDescription"] != nil)
        #expect(dict["NSScreenCaptureUsageDescription"] != nil)
        #expect(dict["NSSpeechRecognitionUsageDescription"] != nil)
    }

    @Test func brainChildEnvironmentCarriesTheLanguage() {
        let env = BrainLaunch.childEnvironment(base: [:], keys: [:])
        #expect(env["FREEFALL_LANG"] == L10n.brainEnvironmentValue)
        #expect(env["FREEFALL_LANG"] == "en" || env["FREEFALL_LANG"] == "zh-Hans")
    }
}
