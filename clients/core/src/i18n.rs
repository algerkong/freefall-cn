//! Translation layer for the clients' user-facing text.
//!
//! English source text is the lookup key: a translation that no longer matches
//! its English message simply stops being found and the English text is shown,
//! so upstream changes never break the clients.
//!
//! Language choice: `FREEFALL_LANG` first, then the POSIX locale variables
//! (`LC_ALL`, `LC_MESSAGES`, `LANG`), then English. Windows passes the system
//! UI language with [`set_language`] at startup when no environment variable
//! names one.

use std::sync::OnceLock;

const ZH_HANS: &str = "zh-Hans";
const ENGLISH: &str = "en";

static LANGUAGE: OnceLock<String> = OnceLock::new();

/// Normalize a locale tag: `zh`, `zh-CN`, `zh_CN.UTF-8` and `zh-Hans` become
/// `zh-Hans`; anything else becomes `en`.
pub fn normalize_language(raw: &str) -> &'static str {
    let value = raw.trim().trim_matches('"').to_ascii_lowercase().replace('_', "-");
    let language = value.split('.').next().unwrap_or("");
    if language == "zh" || language.starts_with("zh-") {
        ZH_HANS
    } else {
        ENGLISH
    }
}

/// Resolve the language from environment variables: the first non-empty one
/// wins, even when it names an unsupported language (which falls back to English).
pub fn detect_language_from(vars: &[(String, String)]) -> &'static str {
    for key in ["FREEFALL_LANG", "LC_ALL", "LC_MESSAGES", "LANG"] {
        if let Some((_, value)) = vars.iter().find(|(k, _)| k == key) {
            if !value.trim().is_empty() {
                return normalize_language(value);
            }
        }
    }
    ENGLISH
}

#[cfg(not(test))]
fn env_language() -> String {
    let vars: Vec<(String, String)> = std::env::vars().collect();
    detect_language_from(&vars).to_string()
}

/// Pin the language (a Windows system language, or an explicit choice). Only
/// the first call has an effect; call it before any translated text.
pub fn set_language(lang: &str) {
    let _ = LANGUAGE.set(normalize_language(lang).to_string());
}

/// The language in use. Unit tests default to English unless `FREEFALL_LANG`
/// is set, so English assertions never depend on the machine's locale.
pub fn current_language() -> &'static str {
    LANGUAGE
        .get_or_init(|| {
            #[cfg(test)]
            {
                std::env::var("FREEFALL_LANG")
                    .ok()
                    .filter(|v| !v.trim().is_empty())
                    .map(|v| normalize_language(&v).to_string())
                    .unwrap_or_else(|| ENGLISH.to_string())
            }
            #[cfg(not(test))]
            {
                env_language()
            }
        })
        .as_str()
}

/// Translate an English key for `lang`. Unknown keys return the key unchanged.
pub fn translate(lang: &str, key: &str) -> String {
    if normalize_language(lang) == ZH_HANS {
        if let Some(zh) = zh_hans(key) {
            return zh.to_string();
        }
    }
    key.to_string()
}

/// Translate `key` for the current language.
pub fn t(key: &str) -> String {
    translate(current_language(), key)
}

/// Translate `key` and replace `{name}` placeholders from `args`.
pub fn tf(key: &str, args: &[(&str, &str)]) -> String {
    let mut text = t(key);
    for (name, value) in args {
        text = text.replace(&format!("{{{name}}}"), value);
    }
    text
}

fn zh_hans(key: &str) -> Option<&'static str> {
    Some(match key {
        // consent
        "consent: accepted on an earlier run for these recipients" => "同意：这些接收方已在之前的运行中接受",
        "the brain on this computer; it names no hosted service" => "本机上的大脑；它没有指定任何托管服务",
        "consent: accepted with --yes for {whom}" => "同意：已通过 --yes 接受向 {whom} 发送",
        "consent: accepted for {whom}" => "同意：已接受向 {whom} 发送",
        "The recipients changed since you last accepted: {names} is new." => {
            "自上次接受以来接收方已变化：{names} 是新增加的。"
        }
        "Freefall sends your screen, the text you type and the text of the app you use to {whom}, while this run lasts.{changed} No screen is sent before you accept. Press Enter to accept, or type n and Enter to stop: " => {
            "在本次运行期间，Freefall 会把你的屏幕、你输入的文字以及你所使用应用的文字发送给 {whom}。{changed} 在你接受之前不会发送任何屏幕内容。按 Enter 接受，或输入 n 并回车停止："
        }
        "no screen sent: Freefall needs your yes before the first frame, and no one could answer (no terminal). Run it in a terminal, or add --yes to accept the recipients it names." => {
            "未发送屏幕：Freefall 在发送第一帧前需要你的同意，但无人可以回答（没有终端）。请在终端中运行，或加上 --yes 接受它指定的接收方。"
        }
        "no screen sent: you did not accept" => "未发送屏幕：你没有同意",
        "cannot keep the consent in {dir}: {error}" => "无法在 {dir} 保存同意记录：{error}",
        // disclosure
        "hosted services: none, the brain's planner, safety check and speech-to-text stay on this computer" => {
            "托管服务：无。大脑的规划器、安全检查与语音转文字都留在本机"
        }
        "hosted services the brain sends screen, text or audio to: {list}" => {
            "大脑向其发送屏幕、文字或音频的托管服务：{list}"
        }
        "the {label} server at {host}" => "位于 {host} 的 {label} 服务",
        "the {label} server set in the brain's config" => "大脑配置中指定的 {label} 服务",
        "the brain at {host}" => "{host} 上的大脑",
        "{company} ({routed} model)" => "{company}（{routed} 模型）",
        // owner
        "Port {asked} is used by another program (not a Freefall brain), so Freefall's brain listens on {port} this time." => {
            "端口 {asked} 被另一个程序占用（不是 Freefall 大脑），因此 Freefall 的大脑这次监听 {port}。"
        }
        "Port {port} is used by another program (not a Freefall brain), and so are ports {first_more} to {last}. Close the program using port {port} (see which one with: {which}), then start Freefall again." => {
            "端口 {port} 被另一个程序占用（不是 Freefall 大脑），端口 {first_more} 到 {last} 也都被占用。请关闭占用端口 {port} 的程序（可用 {which} 查看是哪一个），然后重新启动 Freefall。"
        }
        // transport
        "brain URL must end in {path}" => "大脑 URL 必须以 {path} 结尾",
        "bad brain address: {error}" => "大脑地址无效：{error}",
        "cannot reach the brain: {error}" => "无法连接大脑：{error}",
        "cannot reach the brain" => "无法连接大脑",
        "handshake failed: {error}" => "握手失败：{error}",
        "brain socket reader: {error}" => "大脑套接字读取错误：{error}",
        "only ws:// to a local brain is supported" => "仅支持通过 ws:// 连接本机大脑",
        "no credentials in the brain URL" => "大脑 URL 中不能包含凭据",
        "bad brain address" => "大脑地址无效",
        "the brain must be on this machine (loopback)" => "大脑必须位于本机（回环地址）",
        "bad_command: stopped by the user" => "命令无效：已被用户停止",
        // session
        "brain closed the session: {reason}" => "大脑关闭了会话：{reason}",
        "brain closed the session" => "大脑关闭了会话",
        "another Freefall is running, and its brain serves only the Freefall that started it, so this run sent nothing. Close that Freefall first (on Windows, the \"Freefall brain\" window on the taskbar), then start Freefall again" => {
            "另一个 Freefall 正在运行，它的大脑只服务于启动它的那个 Freefall，因此本次运行没有发送任何内容。请先关闭那个 Freefall（Windows 上为任务栏中的 \"Freefall brain\" 窗口），然后重新启动 Freefall"
        }
        "brain not verified: the program at the brain's address did not prove it is the brain this launch started, so nothing was sent. Another program may hold the port; close Freefall and start it again" => {
            "大脑未通过验证：该地址上的程序未能证明它是本次启动的大脑，因此没有发送任何内容。可能有其他程序占用了端口；请关闭 Freefall 后重新启动"
        }
        "{not_ours} ({detail})" => "{not_ours}（{detail}）",
        "{not_ours} (no session.created from the brain)" => "{not_ours}（大脑没有返回 session.created）",
        "no session.created from the brain" => "大脑没有返回 session.created",
        "Background pointer input refused. Check that the requested point is inside the target window and unobstructed." => {
            "后台指针输入被拒绝。请检查请求的点是否位于目标窗口内且未被遮挡。"
        }
        "Background keyboard/text input refused. Check that the target window is still open and the intended field is selected." => {
            "后台键盘/文本输入被拒绝。请检查目标窗口是否仍然打开，以及是否已选中预期输入框。"
        }
        "no frame: {why}" => "无画面：{why}",
        "capture stopped: {why}" => "捕获已停止：{why}",
        "brain error {code}: {message}" => "大脑错误 {code}：{message}",
        "confirm {approved}: {summary}" => "确认 {approved}：{summary}",
        "released after a failed post: {released}" => "发送失败后已释放：{released}",
        "release failed: {error}" => "释放失败：{error}",
        "bad_command: {error}" => "命令无效：{error}",
        // runner
        "{flag} needs a value" => "{flag} 需要一个值",
        "mode is dry-run, background, guide or drive" => "mode 必须是 dry-run、background、guide 或 drive",
        "seconds must be a number" => "seconds 必须是一个数字",
        "usage: --fake [--brain URL] [--text TEXT] [--mode dry-run|background|guide] [--private NAME] [--seconds N] [--yes]" => {
            "用法：--fake [--brain URL] [--text TEXT] [--mode dry-run|background|guide] [--private NAME] [--seconds N] [--yes]"
        }
        "unknown argument {argument}\n{usage}" => "未知参数 {argument}\n{usage}",
        "drive mode needs the app's consent flow, which this headless client does not have" => {
            "drive 模式需要应用的同意流程，此无界面客户端没有该流程"
        }
        "background mode acts on one app: add --private APP, for example --private notepad" => {
            "background 模式只操作一个应用：请添加 --private APP，例如 --private notepad"
        }
        "--text needs a non-empty request" => "--text 需要一个非空的请求",
        "timed out before the task ended" => "任务结束前已超时",
        "connected, no screen sent (no --text: connection check only)" => {
            "已连接，未发送屏幕（没有 --text：仅检查连接）"
        }
        "brain not verified: this launch did not start the brain" => "大脑未通过验证：本次启动并未启动该大脑",
        "error: {error}" => "错误：{error}",
        "no display" => "没有显示器",
        "no visible window of {name} on any display" => "任何显示器上都看不到 {name} 的可见窗口",
        "session {session} with {brain}" => "会话 {session}，大脑 {brain}",
        "brain verified: it is the brain this launch started" => "大脑已验证：它就是本次启动的大脑",
        "{not_verified} at {url}" => "{not_verified}（地址 {url}）",
        "first capture sent no frame" => "第一次捕获没有发送任何画面",
        "stopped: Esc pressed twice" => "已停止：连按两次 Esc",
        "say: {text}" => "说：{text}",
        "released: {released}" => "已释放：{released}",
        "task stopped" => "任务已停止",
        // windows client
        "only the windows of {name} (Private mode)" => "仅 {name} 的窗口（隐私模式）",
        "your full screen (display 1)" => "你的整个屏幕（显示器 1）",
        "Freefall is sharing {what} with the brain at {brain} until this run ends. Windows draws a yellow border around what is shared. Press Esc twice to stop everything. Esc twice may not reach Freefall while a window running as administrator has focus; click another window first, or close this terminal to stop." => {
            "在本次运行结束前，Freefall 会把{what}共享给 {brain} 上的大脑。Windows 会在共享内容周围绘制黄色边框。连按两次 Esc 可停止一切。当以管理员身份运行的窗口获得焦点时，连按两次 Esc 可能无法送达 Freefall；请先点击其他窗口，或关闭此终端以停止。"
        }
        "cannot start the bundled brain ({program}): {error}" => "无法启动内置大脑（{program}）：{error}",
        "the brain exited ({status}) before it listened on {addr}.{printed}" => {
            "大脑在监听 {addr} 之前就退出了（{status}）。{printed}"
        }
        "the brain did not listen on {addr} within {seconds} s, so it was stopped.{printed}" => {
            "大脑在 {seconds} 秒内没有监听 {addr}，因此已将其停止。{printed}"
        }
        "the brain exited ({status}) during the run.{printed}" => "大脑在运行期间退出了（{status}）。{printed}",
        "exit code {code}" => "退出码 {code}",
        "stopped by a signal" => "被信号终止",
        "Starting the bundled brain on {addr}. It stops when this run ends." => {
            "正在 {addr} 上启动内置大脑。本次运行结束时它会停止。"
        }
        "Start the brain first: run freefall-brain.cmd in another terminal and leave it open, or start Freefall from the Start menu. If you pass --brain with another port, give the brain the same port (freefall-brain.cmd --port N)." => {
            "请先启动大脑：在另一个终端运行 freefall-brain.cmd 并保持打开，或从开始菜单启动 Freefall。如果你用 --brain 指定了另一个端口，请让大脑使用同一端口（freefall-brain.cmd --port N）。"
        }
        "brain: {note}" => "大脑：{note}",
        "the real Windows backends run on Windows only; use --fake here" => {
            "真实的 Windows 后端只能在 Windows 上运行；请在此使用 --fake"
        }
        // linux client
        "the real Linux backends run on Linux only; use --fake here" => {
            "真实的 Linux 后端只能在 Linux 上运行；请在此使用 --fake"
        }
        "Freefall is sharing {what} with the brain at {brain} until this run ends. Press Esc twice to stop everything (on Wayland: the stop shortcut you confirm)." => {
            "在本次运行结束前，Freefall 会把{what}共享给 {brain} 上的大脑。连按两次 Esc 可停止一切（在 Wayland 上是你要确认的停止快捷键）。"
        }
        "{mode} mode needs a way to stop the agent (Esc twice on X11, a bound stop shortcut on Wayland), and none is available" => {
            "{mode} 模式需要一种停止代理的方式（X11 上连按两次 Esc，Wayland 上绑定停止快捷键），但目前没有可用的方式"
        }
        "--max-width must be a number from {min} to {max}" => "--max-width 必须是 {min} 到 {max} 之间的数字",
        "this build has no PipeWire support (Wayland capture); rebuild with --features pipewire" => {
            "此构建没有 PipeWire 支持（Wayland 捕获）；请使用 --features pipewire 重新构建"
        }
        "Private mode needs the AT-SPI bus (at-spi2-core): {error}" => {
            "隐私模式需要 AT-SPI 总线（at-spi2-core）：{error}"
        }
        "no graphical session (DISPLAY or WAYLAND_DISPLAY is not set)" => {
            "没有图形会话（未设置 DISPLAY 或 WAYLAND_DISPLAY）"
        }
        "--max-width needs a value" => "--max-width 需要一个值",
        _ => return None,
    })
}

#[cfg(test)]
mod tests {
    use super::*;

    fn fields(s: &str) -> Vec<String> {
        let mut out = Vec::new();
        let mut rest = s;
        while let Some(start) = rest.find('{') {
            let after = &rest[start + 1..];
            if let Some(end) = after.find('}') {
                let name = &after[..end];
                if !name.is_empty() && name.chars().all(|c| c.is_ascii_alphanumeric() || c == '_') {
                    out.push(name.to_string());
                }
                rest = &after[end + 1..];
            } else {
                break;
            }
        }
        out
    }

    #[test]
    fn normalizes_chinese_locales() {
        for raw in ["zh", "zh-CN", "zh_CN.UTF-8", "zh-Hans", "zh-Hans-CN", "zh-TW"] {
            assert_eq!(normalize_language(raw), ZH_HANS, "{raw}");
        }
        for raw in ["en", "en_US.UTF-8", "fr", "C", "POSIX", "", "  "] {
            assert_eq!(normalize_language(raw), ENGLISH, "{raw}");
        }
    }

    #[test]
    fn detects_language_in_priority_order() {
        let vars = |pairs: &[(&str, &str)]| -> Vec<(String, String)> {
            pairs.iter().map(|(k, v)| (k.to_string(), v.to_string())).collect()
        };
        assert_eq!(detect_language_from(&vars(&[])), ENGLISH);
        assert_eq!(detect_language_from(&vars(&[("LANG", "zh_CN.UTF-8")])), ZH_HANS);
        assert_eq!(
            detect_language_from(&vars(&[("LANG", "zh_CN.UTF-8"), ("LC_ALL", "en_US.UTF-8")])),
            ENGLISH
        );
        assert_eq!(
            detect_language_from(&vars(&[("LC_ALL", "zh_CN.UTF-8"), ("FREEFALL_LANG", "en")])),
            ENGLISH
        );
        assert_eq!(
            detect_language_from(&vars(&[("FREEFALL_LANG", "zh-CN"), ("LANG", "en_US.UTF-8")])),
            ZH_HANS
        );
        assert_eq!(
            detect_language_from(&vars(&[("FREEFALL_LANG", "fr"), ("LANG", "zh_CN.UTF-8")])),
            ENGLISH
        );
    }

    #[test]
    fn unknown_keys_stay_english_and_known_keys_translate() {
        assert_eq!(translate("en", "hello {name}"), "hello {name}");
        assert_eq!(translate("zh-Hans", "hello {name}"), "hello {name}");
        assert_eq!(translate("zh-Hans", "error: {error}"), "错误：{error}");
        assert_eq!(translate("en", "error: {error}"), "error: {error}");
    }

    #[test]
    fn translation_placeholders_match_the_english_keys() {
        for key in all_keys() {
            let zh = zh_hans(key).expect(key);
            let mut k = fields(key);
            let mut z = fields(zh);
            k.sort();
            z.sort();
            assert_eq!(k, z, "placeholders differ for {key:?}");
        }
    }

    fn all_keys() -> Vec<&'static str> {
        // Every arm above; kept in one place so the placeholder test covers all of them.
        vec![
            "consent: accepted on an earlier run for these recipients",
            "the brain on this computer; it names no hosted service",
            "consent: accepted with --yes for {whom}",
            "consent: accepted for {whom}",
            "The recipients changed since you last accepted: {names} is new.",
            "Freefall sends your screen, the text you type and the text of the app you use to {whom}, while this run lasts.{changed} No screen is sent before you accept. Press Enter to accept, or type n and Enter to stop: ",
            "no screen sent: Freefall needs your yes before the first frame, and no one could answer (no terminal). Run it in a terminal, or add --yes to accept the recipients it names.",
            "no screen sent: you did not accept",
            "cannot keep the consent in {dir}: {error}",
            "hosted services: none, the brain's planner, safety check and speech-to-text stay on this computer",
            "hosted services the brain sends screen, text or audio to: {list}",
            "the {label} server at {host}",
            "the {label} server set in the brain's config",
            "the brain at {host}",
            "{company} ({routed} model)",
            "Port {asked} is used by another program (not a Freefall brain), so Freefall's brain listens on {port} this time.",
            "Port {port} is used by another program (not a Freefall brain), and so are ports {first_more} to {last}. Close the program using port {port} (see which one with: {which}), then start Freefall again.",
            "brain URL must end in {path}",
            "bad brain address: {error}",
            "cannot reach the brain: {error}",
            "cannot reach the brain",
            "handshake failed: {error}",
            "brain socket reader: {error}",
            "only ws:// to a local brain is supported",
            "no credentials in the brain URL",
            "bad brain address",
            "the brain must be on this machine (loopback)",
            "bad_command: stopped by the user",
            "brain closed the session: {reason}",
            "brain closed the session",
            "another Freefall is running, and its brain serves only the Freefall that started it, so this run sent nothing. Close that Freefall first (on Windows, the \"Freefall brain\" window on the taskbar), then start Freefall again",
            "brain not verified: the program at the brain's address did not prove it is the brain this launch started, so nothing was sent. Another program may hold the port; close Freefall and start it again",
            "{not_ours} ({detail})",
            "{not_ours} (no session.created from the brain)",
            "no session.created from the brain",
            "Background pointer input refused. Check that the requested point is inside the target window and unobstructed.",
            "Background keyboard/text input refused. Check that the target window is still open and the intended field is selected.",
            "no frame: {why}",
            "capture stopped: {why}",
            "brain error {code}: {message}",
            "confirm {approved}: {summary}",
            "released after a failed post: {released}",
            "release failed: {error}",
            "bad_command: {error}",
            "{flag} needs a value",
            "mode is dry-run, background, guide or drive",
            "seconds must be a number",
            "usage: --fake [--brain URL] [--text TEXT] [--mode dry-run|background|guide] [--private NAME] [--seconds N] [--yes]",
            "unknown argument {argument}\n{usage}",
            "drive mode needs the app's consent flow, which this headless client does not have",
            "background mode acts on one app: add --private APP, for example --private notepad",
            "--text needs a non-empty request",
            "timed out before the task ended",
            "connected, no screen sent (no --text: connection check only)",
            "brain not verified: this launch did not start the brain",
            "error: {error}",
            "no display",
            "no visible window of {name} on any display",
            "session {session} with {brain}",
            "brain verified: it is the brain this launch started",
            "{not_verified} at {url}",
            "first capture sent no frame",
            "stopped: Esc pressed twice",
            "say: {text}",
            "released: {released}",
            "task stopped",
            "only the windows of {name} (Private mode)",
            "your full screen (display 1)",
            "Freefall is sharing {what} with the brain at {brain} until this run ends. Windows draws a yellow border around what is shared. Press Esc twice to stop everything. Esc twice may not reach Freefall while a window running as administrator has focus; click another window first, or close this terminal to stop.",
            "cannot start the bundled brain ({program}): {error}",
            "the brain exited ({status}) before it listened on {addr}.{printed}",
            "the brain did not listen on {addr} within {seconds} s, so it was stopped.{printed}",
            "the brain exited ({status}) during the run.{printed}",
            "exit code {code}",
            "stopped by a signal",
            "Starting the bundled brain on {addr}. It stops when this run ends.",
            "Start the brain first: run freefall-brain.cmd in another terminal and leave it open, or start Freefall from the Start menu. If you pass --brain with another port, give the brain the same port (freefall-brain.cmd --port N).",
            "brain: {note}",
            "the real Windows backends run on Windows only; use --fake here",
            "the real Linux backends run on Linux only; use --fake here",
            "Freefall is sharing {what} with the brain at {brain} until this run ends. Press Esc twice to stop everything (on Wayland: the stop shortcut you confirm).",
            "{mode} mode needs a way to stop the agent (Esc twice on X11, a bound stop shortcut on Wayland), and none is available",
            "--max-width must be a number from {min} to {max}",
            "this build has no PipeWire support (Wayland capture); rebuild with --features pipewire",
            "Private mode needs the AT-SPI bus (at-spi2-core): {error}",
            "no graphical session (DISPLAY or WAYLAND_DISPLAY is not set)",
            "--max-width needs a value",
        ]
    }

    #[test]
    fn tf_replaces_placeholders() {
        assert_eq!(
            translate("zh-Hans", "cannot reach the brain: {error}").replace("{error}", "refused"),
            "无法连接大脑：refused"
        );
    }

    #[test]
    fn tf_replaces_all_named_placeholders() {
        let text = tf("error: {error}", &[("error", "boom")]);
        if current_language() == ZH_HANS {
            assert_eq!(text, "错误：boom");
        } else {
            assert_eq!(text, "error: boom");
        }
    }
}
