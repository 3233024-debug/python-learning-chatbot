import os
import streamlit as st
import streamlit.components.v1 as components
from google import genai
from google.genai import types

# =========================================
# 🌈 ページ設定
# =========================================

st.set_page_config(
    page_title="わくわく！Pythonラボ",
    page_icon="🐼",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# =========================================
# 🎨 デザイン
# =========================================

st.markdown("""
<style>
.stApp {
    background: linear-gradient(
        135deg, #fff5fb 0%, #f0f7ff 50%, #f2fff7 100%
    );
}

.block-container {
    max-width: 1100px;
    padding: 1.5rem 1.5rem 3rem 1.5rem;
}

h1, h2, h3 {
    color: #6047ad !important;
}

p, li {
    color: #45445c;
    line-height: 1.8;
}

.stButton > button,
.stFormSubmitButton > button {
    border: 0;
    border-radius: 14px;
    min-height: 45px;
    background: linear-gradient(100deg, #8b6ce8, #6798f5);
    color: white;
    font-weight: 800;
}

.stButton > button:hover,
.stFormSubmitButton > button:hover {
    color: white;
    border: 0;
    filter: brightness(1.05);
}

.stTextArea textarea {
    border: 2px solid #e1d9ff;
    border-radius: 14px;
    background: white;
    color: #303047;
    line-height: 1.8;
}

div[role="radiogroup"] {
    background: #ffffffc9;
    border: 1px solid #e8e0ff;
    border-radius: 20px;
    padding: 14px 16px;
    gap: 12px;
}

div[role="radiogroup"] label {
    color: #4c4770;
    font-weight: 650;
}

[data-testid="stChatMessage"] {
    background: #ffffffc9;
    border: 1px solid #ebe5ff;
    border-radius: 18px;
    padding: 1rem;
    margin-bottom: 1rem;
}

[data-testid="stForm"] {
    background: #ffffffbd;
    border: 1px solid #e7dfff;
    border-radius: 18px;
    padding: 16px;
}

@media (max-width: 700px) {
    .block-container {
        padding: 1rem 1rem 2rem 1rem;
    }
}
</style>
""", unsafe_allow_html=True)

# =========================================
# 🐼 ヘッダー
# =========================================

st.markdown("""
<div style="
    background: linear-gradient(120deg, #e8ddff, #dff1ff, #dcffed);
    border: 2px solid white;
    border-radius: 24px;
    padding: 28px 24px;
    text-align: center;
    margin-bottom: 20px;
">
    <div style="font-size: 52px;">🐼 🐸 🐰</div>
    <div style="
        font-size: 30px;
        font-weight: 900;
        color: #6047ad;
        margin: 8px 0;
    ">
        わくわく！Pythonラボ
    </div>
    <div style="font-size: 16px; color: #514c75; line-height: 1.9;">
        🎮 ゲームを作ろう！<br>
        💡 アイデアを形にしよう！<br>
        🌟 AI先生と楽しくプログラミング！
    </div>
</div>
""", unsafe_allow_html=True)

# =========================================
# 🔑 APIキー確認
# =========================================

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    try:
        api_key = st.secrets.get("GEMINI_API_KEY")
    except Exception:
        api_key = None

if not api_key:
    st.error(
        "🔑 APIキーが設定されていません。"
        "Streamlit CloudのSecrets設定を確認してください。"
    )
    st.stop()

# =========================================
# 🤖 Geminiクライアント
# =========================================

@st.cache_resource
def get_client(key):
    return genai.Client(
        api_key=key,
        http_options={"timeout": 60000},
    )

client = get_client(api_key)

mode_options = [
    "🐍 Pythonに質問する",
    "🔮 おみくじゲームを作る",
    "✊ じゃんけんゲームを作る",
    "🛠️ 作ったゲームを改良する",
]

mode_map = {
    "🐍 Pythonに質問する": "Pythonに質問する",
    "🔮 おみくじゲームを作る": "おみくじゲームを作る",
    "✊ じゃんけんゲームを作る": "じゃんけんゲームを作る",
    "🛠️ 作ったゲームを改良する": "作ったゲームを改良する",
}

if "editor_reset_versions" not in st.session_state:
    st.session_state.editor_reset_versions = {
        name: 0 for name in mode_map.values()
    }

# radioウィジェットの現在値を先に読み、コード欄を選択中モードに紐づける
selected_mode = st.session_state.get("mode_selector", mode_options[0])
mode = mode_map.get(selected_mode, mode_map[mode_options[0]])

# =========================================
# 🧪 Pythonコード実行エリア
# =========================================

st.markdown("""
<div style="
    background: white;
    border: 2px solid #dcd4ff;
    border-radius: 20px;
    padding: 18px 20px;
    margin: 12px 0;
">
    <div style="font-size: 24px; font-weight: 850; color: #6047ad;">
        🧪 Pythonコード実験室
    </div>
    <div style="color: #66617f; line-height: 1.8;">
        自分のコードを書いて、実行してみよう！<br>
        失敗しても大丈夫。何度でも挑戦できるよ！
    </div>
</div>
""", unsafe_allow_html=True)

components.html(
    r"""
    <div style="
        font-family: Arial, sans-serif;
        background: white;
        border: 2px solid #e4dcff;
        border-radius: 18px;
        padding: 16px;
        box-sizing: border-box;
    ">
        <div style="
            color: #6047ad;
            font-size: 17px;
            font-weight: bold;
            margin-bottom: 10px;
        ">
            💻 コード入力
        </div>

        <textarea id="code" spellcheck="false" style="
            box-sizing: border-box;
            width: 100%;
            height: 220px;
            resize: vertical;
            font-family: Consolas, monospace;
            font-size: 14px;
            line-height: 1.7;
            padding: 14px;
            border: 2px solid #ddd5ff;
            border-radius: 12px;
            background: #faf9ff;
            color: #302d46;
"></textarea>

        <button id="prepare" style="
            margin-top: 12px;
            width: 100%;
            padding: 13px;
            border: 0;
            border-radius: 12px;
            background: linear-gradient(100deg, #8b6ce8, #6798f5);
            color: white;
            font-size: 16px;
            font-weight: bold;
            cursor: pointer;
        ">
            ▶ コードを実行する！
        </button>

        <div id="input-area" style="
            display: none;
            background: #f4f0ff;
            border: 2px solid #cfc2ff;
            border-radius: 14px;
            padding: 15px;
            margin-top: 15px;
        ">
            <div style="
                font-size: 19px;
                font-weight: bold;
                color: #6047ad;
                margin-bottom: 10px;
            ">
                ⌨️ Pythonの入力コーナー
            </div>

            <div id="input-fields"></div>

            <button id="execute" style="
                margin-top: 15px;
                width: 100%;
                padding: 13px;
                border: 0;
                border-radius: 12px;
                background: #23836b;
                color: white;
                font-size: 16px;
                font-weight: bold;
                cursor: pointer;
            ">
                ✅ 入力内容で実行！
            </button>
        </div>

        <div id="status" aria-live="polite" style="
            margin: 12px 0;
            color: #6353a0;
            font-size: 14px;
            line-height: 1.7;
        ">
            🌟 準備OK！実行ボタンを押してみよう。
        </div>

        <div style="
            color: #23836b;
            font-size: 17px;
            font-weight: bold;
            margin: 12px 0 8px;
        ">
            📺 実行結果
        </div>

        <pre id="output" style="
            box-sizing: border-box;
            background: #24243a;
            color: #e5e8ff;
            padding: 16px;
            height: 300px;
            overflow: auto;
            white-space: pre-wrap;
            overflow-wrap: anywhere;
            border: 2px solid #393958;
            border-radius: 12px;
            margin: 0;
            font-family: Consolas, monospace;
            font-size: 14px;
            line-height: 1.8;
        ">✨ ここに実行結果が表示されるよ！</pre>

        <div style="
            color: #77718e;
            font-size: 12px;
            margin-top: 10px;
            line-height: 1.7;
        ">
            💡 input()を使うと、ここに入力欄が表示されるよ！<br>
            くり返し文の中のinput()にも、必要な回数分の入力欄を用意するよ。<br>
            入力欄に答えを書いてから「入力内容で実行！」を押してね。
        </div>
    </div>

    <script>
    const prepareButton = document.getElementById("prepare");
    const executeButton = document.getElementById("execute");
    const codeArea = document.getElementById("code");
    const output = document.getElementById("output");
    const status = document.getElementById("status");
    const inputArea = document.getElementById("input-area");
    const inputFields = document.getElementById("input-fields");

    // モードごとにコードを保存し、切り替えて戻ったときに復元する
    const editorStorageKey = "wakuwaku_python_lab_code___MODE_KEY__";
    const editorResetVersion = "__RESET_VERSION__";
    try {
        const savedResetVersion = localStorage.getItem(editorStorageKey + "_reset");
        if (savedResetVersion !== editorResetVersion) {
            localStorage.removeItem(editorStorageKey);
            localStorage.removeItem(editorStorageKey + "_output");
            localStorage.removeItem(editorStorageKey + "_status");
            localStorage.removeItem(editorStorageKey + "_scores");
            localStorage.setItem(editorStorageKey + "_reset", editorResetVersion);
            codeArea.value = "";
            output.textContent = "✨ ここに実行結果が表示されるよ！";
        } else {
            const savedCode = localStorage.getItem(editorStorageKey);
            const savedOutput = localStorage.getItem(editorStorageKey + "_output");
            const savedStatus = localStorage.getItem(editorStorageKey + "_status");
            if (savedCode !== null) codeArea.value = savedCode;
            if (savedOutput !== null) output.textContent = savedOutput;
            if (savedStatus !== null) status.textContent = savedStatus;
        }
        codeArea.addEventListener("input", () => {
            localStorage.setItem(editorStorageKey, codeArea.value);
        });
    } catch (error) {
        // ブラウザで保存機能が使えない場合も、エディタ自体は利用できる
    }

    let pyodide = null;
    let currentCode = "";
    let inputCount = 0;
    let previousPreparedCode = null;
    let gameNamespaceReady = false;

    // Pythonコード内のinput()を数える
    function countInputs(code) {
        const matches = code.match(/\binput\s*\(/g);
        return matches ? matches.length : 0;
    }

    // input()の数だけ入力欄を作る
    function makeInputFields(count) {
        inputFields.innerHTML = "";

        for (let i = 0; i < count; i++) {
            const wrapper = document.createElement("div");
            wrapper.style.marginBottom = "14px";

            const label = document.createElement("label");
            label.textContent = `🐼 ${i + 1}回目の入力`;
            label.style.display = "block";
            label.style.fontWeight = "bold";
            label.style.color = "#6047ad";
            label.style.marginBottom = "6px";

            const input = document.createElement("input");
            input.type = "text";
            input.id = `python-input-${i}`;
            input.placeholder = `${i + 1}回目の答えを入力してね！`;
            input.style.width = "100%";
            input.style.boxSizing = "border-box";
            input.style.padding = "12px";
            input.style.border = "2px solid #ddd5ff";
            input.style.borderRadius = "10px";
            input.style.fontSize = "15px";

            wrapper.appendChild(label);
            wrapper.appendChild(input);
            inputFields.appendChild(wrapper);
        }

        inputArea.style.display = count > 0 ? "block" : "none";
    }

    // Pyodideを準備する
    async function preparePyodide() {
        if (!pyodide) {
            status.textContent = "⏳ Pythonを準備しています...";

            if (!window.loadPyodide) {
                await new Promise((resolve, reject) => {
                    const script = document.createElement("script");
                    script.src =
                        "https://cdn.jsdelivr.net/pyodide/v0.27.7/full/pyodide.js";
                    script.onload = resolve;
                    script.onerror = () => reject(
                        new Error("Python実行環境を読み込めませんでした。")
                    );
                    document.head.appendChild(script);
                });
            }

            pyodide = await loadPyodide();
        }

        // input()の実行回数をPythonの構文木から数える。
        // range(3)などの固定回数ループ内にあるinput()も回数に反映する。
        pyodide.runPython(`
import ast
import json

def wakuwaku_prepare_code(source):
    # 同じコードの再実行時に、記録用変数の初期化だけを保護する。
    persistent_names = {"win_count", "lose_count", "draw_count", "play_count"}
    try:
        tree = ast.parse(source)
    except SyntaxError:
        return source

    new_body = []
    for stmt in tree.body:
        if isinstance(stmt, ast.Assign) and len(stmt.targets) == 1:
            target = stmt.targets[0]
            if isinstance(target, ast.Name) and target.id in persistent_names:
                name = target.id
                guard = ast.If(
                    test=ast.UnaryOp(
                        op=ast.Not(),
                        operand=ast.Compare(
                            left=ast.Constant(value=name),
                            ops=[ast.In()],
                            comparators=[
                                ast.Call(
                                    func=ast.Name(id="globals", ctx=ast.Load()),
                                    args=[],
                                    keywords=[]
                                )
                            ]
                        )
                    ),
                    body=[stmt],
                    orelse=[]
                )
                new_body.append(guard)
                continue
        new_body.append(stmt)

    tree.body = new_body
    ast.fix_missing_locations(tree)
    return ast.unparse(tree)

def _wakuwaku_count_input_expr(node):
    return sum(
        1 for item in ast.walk(node)
        if isinstance(item, ast.Call)
        and isinstance(item.func, ast.Name)
        and item.func.id == "input"
    )

def _wakuwaku_count_input_block(statements):
    total = 0
    for stmt in statements:
        if isinstance(stmt, (ast.For, ast.AsyncFor)):
            loop_count = 1
            if (isinstance(stmt.iter, ast.Call)
                and isinstance(stmt.iter.func, ast.Name)
                and stmt.iter.func.id == "range"):
                try:
                    range_args = [ast.literal_eval(arg) for arg in stmt.iter.args]
                    if 1 <= len(range_args) <= 3 and all(isinstance(x, int) for x in range_args):
                        loop_count = len(range(*range_args))
                except Exception:
                    loop_count = 1
            total += _wakuwaku_count_input_expr(stmt.iter)
            total += loop_count * _wakuwaku_count_input_block(stmt.body)
            total += _wakuwaku_count_input_block(stmt.orelse)
        elif isinstance(stmt, ast.If):
            total += _wakuwaku_count_input_expr(stmt.test)
            total += max(
                _wakuwaku_count_input_block(stmt.body),
                _wakuwaku_count_input_block(stmt.orelse)
            )
        elif isinstance(stmt, ast.While):
            # while文は実行回数を事前に確定できないため、まず1回分を用意する。
            total += _wakuwaku_count_input_expr(stmt.test)
            total += _wakuwaku_count_input_block(stmt.body)
        elif isinstance(stmt, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda)):
            # 関数本体は呼び出されたときに実行されるため、ここでは数えない。
            continue
        else:
            total += _wakuwaku_count_input_expr(stmt)
    return total

def wakuwaku_count_inputs(source):
    try:
        tree = ast.parse(source)
        return _wakuwaku_count_input_block(tree.body)
    except SyntaxError:
        # 文法エラー時は従来どおりの簡易カウントにして、実行時に文法エラーを表示する。
        import re
        return len(re.findall(r"\\binput\\s*\\(", source))
`);
    }

    function countInputs(code) {
        pyodide.globals.set("_wakuwaku_source_code", code);
        return pyodide.runPython("wakuwaku_count_inputs(_wakuwaku_source_code)");
    }

    // じゃんけんの記録をブラウザに保存する（同じコードの再実行で引き継ぐ）
    const scoreStorageKey = editorStorageKey + "_scores";

    function loadSavedScores() {
        try {
            const saved = JSON.parse(localStorage.getItem(scoreStorageKey) || "null");
            if (saved && saved.code === currentCode && saved.values) {
                return JSON.stringify(saved.values);
            }
        } catch (error) {
            // 保存データが読めない場合は、新しい記録として開始する
        }
        return "{}";
    }

    function saveScores() {
        try {
            pyodide.runPython(`
import json
_wakuwaku_score_names = ("win_count", "lose_count", "draw_count", "play_count")
_wakuwaku_scores = {
    name: game_namespace[name]
    for name in _wakuwaku_score_names
    if name in game_namespace
    and isinstance(game_namespace[name], (int, float, str, bool))
}
`);
            const values = pyodide.runPython("json.dumps(_wakuwaku_scores)");
            localStorage.setItem(scoreStorageKey, JSON.stringify({
                code: currentCode,
                values: JSON.parse(values)
            }));
        } catch (error) {
            // 保存できない環境でもゲームの実行は続ける
        }
    }

    // 最初のボタン：コードを確認して入力欄を作る
    prepareButton.addEventListener("click", async () => {
        const newCode = codeArea.value;

        // コードが変わったときだけ、プレイ回数を含むPythonの状態をリセット
        if (previousPreparedCode !== newCode) {
            previousPreparedCode = newCode;
            gameNamespaceReady = false;
            try {
                const saved = JSON.parse(localStorage.getItem(scoreStorageKey) || "null");
                if (saved && saved.code !== newCode) {
                    localStorage.removeItem(scoreStorageKey);
                }
            } catch (error) {
                localStorage.removeItem(scoreStorageKey);
            }

            if (pyodide) {
                try {
                    pyodide.runPython("game_namespace = {}");
                    gameNamespaceReady = true;
                } catch (e) {
                    gameNamespaceReady = false;
                }
            }
        }

        currentCode = newCode;

        output.textContent = "";
        inputFields.innerHTML = "";

        try {
            await preparePyodide();
            inputCount = countInputs(currentCode);

            if (inputCount > 0) {
                makeInputFields(inputCount);

                status.textContent =
                    `✏️ ${inputCount}個の入力欄を用意したよ！答えを入力してね。`;

                document.getElementById("python-input-0").focus();
            } else {
                inputArea.style.display = "none";
                await runPython([]);
            }

        } catch (error) {
            output.textContent = String(error);
            status.textContent = "💦 Pythonの準備中にエラーが発生しました。";
        }
    });

    // 2つ目のボタン：入力内容を集めてPythonを実行
    executeButton.addEventListener("click", async () => {
        const values = [];

        for (let i = 0; i < inputCount; i++) {
            const field = document.getElementById(`python-input-${i}`);

            if (!field.value.trim()) {
                status.textContent =
                    `⚠️ ${i + 1}回目の入力欄に答えを入力してね！`;
                field.focus();
                return;
            }

            values.push(field.value);
        }

        executeButton.disabled = true;
        prepareButton.disabled = true;

        await runPython(values);

        executeButton.disabled = false;
        prepareButton.disabled = false;
    });

    // Pythonを実行する
    async function runPython(values) {
        output.textContent = "";
        status.textContent = "🐍 Pythonを実行しています...";

        try {
            await preparePyodide();

            if (!gameNamespaceReady) {
                pyodide.runPython("game_namespace = {}");
                gameNamespaceReady = true;
            }

            const captured = [];

            pyodide.setStdout({
                batched: (text) => captured.push(text)
            });

            pyodide.setStderr({
                batched: (text) => captured.push(text)
            });

            // 入力値をUTF-8のバイト列にして順番に渡す
            let inputBuffer = [];

            for (const value of values) {
                const bytes = new TextEncoder().encode(value + "\n");
                inputBuffer.push(...bytes);
            }

            pyodide.setStdin({
                stdin: () => {
                    if (inputBuffer.length === 0) {
                        return null;
                    }

                    return inputBuffer.shift();
                },
                isatty: true
            });

            // ブラウザに保存していた記録をPythonの名前空間へ戻す
            pyodide.globals.set("site_persisted_scores_json", loadSavedScores());
            pyodide.runPython(
                "game_namespace.update(json.loads(site_persisted_scores_json))"
            );

            // 記録用変数の「= 0」は初回だけ実行するように整えてから実行
            pyodide.globals.set("site_user_code", currentCode);
            await pyodide.runPythonAsync(
                "exec(compile(wakuwaku_prepare_code(site_user_code), '<user code>', 'exec'), game_namespace)"
            );

            // 実行結果に関係する記録をブラウザへ保存
            saveScores();

            let resultText = captured.join("\n") ||
                "🎉 実行完了！表示する結果はありません。";

            // play_countが定義されているゲームだけ、実行結果に回数を追加
            const hasPlayCount = pyodide.runPython(
                "'play_count' in game_namespace"
            );

            if (hasPlayCount) {
                const playCount = pyodide.runPython(
                    "game_namespace.get('play_count')"
                );

                if (Number.isInteger(playCount) && playCount >= 0) {
                    resultText += `\n\n🎮 このコードでのプレイ回数：${playCount}回`;
                }
            }

            output.textContent = resultText;
            status.textContent = "🎉 実行成功！よくできました！";
            localStorage.setItem(editorStorageKey + "_output", output.textContent);
            localStorage.setItem(editorStorageKey + "_status", status.textContent);

                } catch (error) {
            const errorText = String(error);
            output.textContent = errorText;

            let explanation = "エラーの原因を特定できませんでした。エラー文を確認してみよう！";

            if (errorText.includes("SyntaxError")) {
                explanation = "📝 文法エラーだよ！\nカッコや引用符の閉じ忘れ、コロンの付け忘れなどを確認してみよう。";
            } else if (errorText.includes("NameError")) {
                explanation = "🔍 名前エラーだよ！\n変数名や関数名のスペルが正しいか確認してみよう。";
            } else if (errorText.includes("TypeError")) {
                explanation = "🧩 型エラーだよ！\n数字と文字列など、種類の違うデータを間違った方法で使っていないか確認してみよう。";
            } else if (errorText.includes("IndentationError")) {
                explanation = "📐 インデントエラーだよ！\n行の先頭の空白や字下げがそろっているか確認してみよう。";
            } else if (errorText.includes("IndexError")) {
                explanation = "📦 リストの範囲エラーだよ！\n存在しない番号のデータを取り出そうとしていないか確認してみよう。";
            } else if (errorText.includes("ZeroDivisionError")) {
                explanation = "➗ 0で割ろうとしているよ！\n割り算の右側が0になっていないか確認してみよう。";
            } else if (errorText.includes("EOFError")) {
                explanation = "⌨️ 入力が途中で終了したよ！\ninput()の入力をキャンセルしていないか確認してみよう。";
            }

            output.textContent =
                "【エラーの内容】\n" + errorText +
                "\n\n【💡 AI先生からのヒント】\n" + explanation;

            status.textContent =
                "💦 エラーを見つけたよ！ヒントを参考に直してみよう。";
            localStorage.setItem(editorStorageKey + "_output", output.textContent);
            localStorage.setItem(editorStorageKey + "_status", status.textContent);
        }
    }
    </script>
    """.replace("__MODE_KEY__", mode.replace(" ", "_")).replace("__RESET_VERSION__", str(st.session_state.editor_reset_versions[mode])),
    height=1100,
    scrolling=True,
)


# =========================================
# 🎮 学習モード選択
# =========================================

st.markdown("""
<div style="
    text-align: center;
    background: linear-gradient(120deg, #fff0fa, #f0edff);
    border-radius: 18px;
    padding: 18px;
    margin: 20px 0 14px 0;
">
    <div style="font-size: 28px;">🎮 🌈 💡</div>
    <div style="
        color: #6047ad;
        font-size: 24px;
        font-weight: 900;
    ">
        どの冒険に出発する？
    </div>
    <div style="color: #68617f; line-height: 1.8;">
        好きなモードを選んで、AI先生と学ぼう！
    </div>
</div>
""", unsafe_allow_html=True)

mode_options = [
    "🐍 Pythonに質問する",
    "🔮 おみくじゲームを作る",
    "✊ じゃんけんゲームを作る",
    "🛠️ 作ったゲームを改良する",
]

mode_map = {
    "🐍 Pythonに質問する": "Pythonに質問する",
    "🔮 おみくじゲームを作る": "おみくじゲームを作る",
    "✊ じゃんけんゲームを作る": "じゃんけんゲームを作る",
    "🛠️ 作ったゲームを改良する": "作ったゲームを改良する",
}

selected_mode = st.radio(
    "学習モード",
    mode_options,
    key="mode_selector",
    label_visibility="collapsed",
)

mode = mode_map[selected_mode]
mode_descriptions = {
    "Pythonに質問する": "わからないことをAI先生に聞いてみよう！",
    "おみくじゲームを作る": "運だめしゲームを作ってみよう！",
    "じゃんけんゲームを作る": "コンピューターと勝負しよう！",
    "作ったゲームを改良する": "今あるゲームに新しい機能を追加しよう！",
}

st.markdown(f"""
<div style="
    background: #dff1ff;
    border-radius: 12px;
    padding: 18px 22px;
    margin: 16px 0;
    color: #45445c;
    font-size: 20px;
">
    🌟 {mode_descriptions[mode]}
</div>
""", unsafe_allow_html=True)

# =========================================
# 📚 モード別の指示と固定カリキュラム
# =========================================

GAME_CURRICULUM = {
    "おみくじゲームを作る": [
        {
            "title": "ステップ1：randomを使う準備",
            "task": "おみくじをランダムにする準備をしよう。次の1行を書いて送ってね。",
            "code": "import random",
            "hint": "randomという機能を使うには、最初に import random と書くよ。",
            "check": "import random を正しく書けていること。",
        },
        {
            "title": "ステップ2：おみくじの結果を用意",
            "task": "運勢の候補をリストに入れよう。次の1行を書いて送ってね。",
            "code": 'omikuji = ["大吉", "中吉", "小吉", "凶"]',
            "hint": "リストは [ ] で囲み、文字はそれぞれ \" \" で囲むよ。",
            "check": "omikuji という変数に4つの運勢を入れたリストを代入していること。",
        },
        {
            "title": "ステップ3：運勢を1つ選ぶ",
            "task": "リストから運勢をランダムに1つ選び、resultという変数に入れよう。",
            "code": "result = random.choice(omikuji)",
            "hint": "random.choice(リスト名) で、リストから1つ選べるよ。",
            "check": "random.choice(omikuji) の結果を result に代入していること。",
        },
        {
            "title": "ステップ4：結果を表示する",
            "task": "resultの中身を画面に表示しよう。",
            "code": 'print("今日の運勢は", result, "です！")',
            "hint": "print() のカッコの中に、文章と result を入れよう。",
            "check": "printを使い、resultを含む運勢メッセージを表示していること。",
        },
        {
            "title": "ステップ5：ゲームを完成させる",
            "task": "これまでの4行を上から順番につなげて、コード入力エリアに貼り付けて実行しよう。実行できたら「完成」と送ってね。",
            "code": 'import random\nomikuji = ["大吉", "中吉", "小吉", "凶"]\nresult = random.choice(omikuji)\nprint("今日の運勢は", result, "です！")',
            "hint": "4行を順番どおりにつなげてね。1行目から4行目まで、全部必要だよ。",
            "check": "完成コードが正しく実行できること。",
        },
    ],
    "じゃんけんゲームを作る": [
        {
            "title": "ステップ1：randomを使う準備",
            "task": "コンピューターの手をランダムに決める準備をしよう。次の1行を書いて送ってね。",
            "code": "import random",
            "hint": "randomという機能を使うには、最初に import random と書くよ。",
            "check": "import random を正しく書けていること。",
        },
        {
            "title": "ステップ2：手のリストを作る",
            "task": "グー・チョキ・パーをリストに入れよう。",
            "code": 'hands = ["グー", "チョキ", "パー"]',
            "hint": "handsという名前のリストを作り、3つの手を文字列で入れよう。",
            "check": "hands にグー・チョキ・パーの3つが入っていること。",
        },
        {
            "title": "ステップ3：自分の手を入力する",
            "task": "自分の手を入力してもらい、playerという変数に入れよう。",
            "code": 'player = input("グー・チョキ・パーを入力してね：")',
            "hint": "input()を使うと、遊ぶ人に文字を入力してもらえるよ。",
            "check": "input()の入力結果をplayerに代入していること。",
        },
        {
            "title": "ステップ4：コンピューターの手を決める",
            "task": "handsからランダムに1つ選び、computerという変数に入れよう。",
            "code": "computer = random.choice(hands)",
            "hint": "random.choice(hands) を使うと、3つの手から1つ選べるよ。",
            "check": "random.choice(hands) の結果をcomputerに代入していること。",
        },
        {
            "title": "ステップ5：お互いの手を表示する",
            "task": "自分とコンピューターの手を表示しよう。",
            "code": 'print("あなた:", player)\nprint("コンピューター:", computer)',
            "hint": "print()を2回使い、それぞれplayerとcomputerを表示するよ。",
            "check": "playerとcomputerの両方をprintで表示していること。",
        },
        {
            "title": "ステップ6：勝ち負けを判定する",
            "task": "if・elif・elseを使って、あいこ・自分の勝ち・自分の負けを判定しよう。",
            "code": 'if player == computer:\n    print("あいこ！")\nelif (player == "グー" and computer == "チョキ") or (player == "チョキ" and computer == "パー") or (player == "パー" and computer == "グー"):\n    print("あなたの勝ち！")\nelse:\n    print("あなたの負け！")',
            "hint": "同じ手ならあいこ。勝ちの組み合わせをelifで調べ、それ以外をelseにするよ。条件の最後に : を付け、次の行は字下げするよ。",
            "check": "同じ手・プレイヤーの勝ち3通り・それ以外の負けを判定できるif/elif/elseになっていること。",
        },
        {
            "title": "ステップ7：ゲームを完成させる",
            "task": "これまでのコードを順番につなげてコード入力エリアで実行しよう。自分の手を入力して、結果が表示されたら「完成」と送ってね。",
            "code": 'import random\nhands = ["グー", "チョキ", "パー"]\nplayer = input("グー・チョキ・パーを入力してね：")\ncomputer = random.choice(hands)\nprint("あなた:", player)\nprint("コンピューター:", computer)\nif player == computer:\n    print("あいこ！")\nelif (player == "グー" and computer == "チョキ") or (player == "チョキ" and computer == "パー") or (player == "パー" and computer == "グー"):\n    print("あなたの勝ち！")\nelse:\n    print("あなたの負け！")',
            "hint": "ステップ1〜6のコードを上から順につなげよう。ifの中の行は半角スペース4つ分字下げしてね。",
            "check": "完成コードが正しく実行でき、3つの結果のいずれかが表示されること。",
        },
    ],
}

def game_step_message(game_mode, step_index):
    steps = GAME_CURRICULUM[game_mode]
    step = steps[step_index]
    return (
        f"🌟 **{step['title']}**\n\n"
        f"{step['task']}\n\n"
        f"```python\n{step['code']}\n```\n\n"
        "上のコードをチャット欄に入力して送ってね。分からなくなったら「ヒント」と送ろう！"
    )

instructions = {
    "Pythonに質問する": """
Pythonについて、初心者にも分かる日本語で説明してください。
短いコード例を入れてください。
一度に説明しすぎず、必要なら例を使ってください。
""",
    "おみくじゲームを作る": """
固定カリキュラムに沿って進めます。現在のステップの課題だけを確認し、順番を変えたり飛ばしたりしないでください。
判定プロンプトの指定に従い、回答の先頭に必ず [判定: OK] または [判定: RETRY] を付けてください。
""",
    "じゃんけんゲームを作る": """
固定カリキュラムに沿って進めます。現在のステップの課題だけを確認し、順番を変えたり飛ばしたりしないでください。
判定プロンプトの指定に従い、回答の先頭に必ず [判定: OK] または [判定: RETRY] を付けてください。
""",
    "作ったゲームを改良する": """
あなたは、小学生にも分かりやすく教えるPythonゲーム改良アシスタントです。
特におみくじゲームとじゃんけんゲームを改良します。
最初に、改良したいゲームと追加したい機能を確認してください。
コードがまだない場合は、改良したいゲームのコードを貼り付けてもらってください。

おみくじゲームの改良例：
・大吉、中吉、小吉、凶などを追加する
・ラッキーカラーやラッキーアイテムを追加する
・結果に合わせたメッセージを表示する

じゃんけんゲームの改良例：
・勝ち、負け、あいこの回数を記録する
・3回勝負にする
・連勝記録を表示する

送られたコードを確認し、元のゲームの良いところを残してください。
希望された部分を中心に改良し、変更点を初心者にも分かる言葉で説明してください。
必要に応じて実行できるコード全体を示してください。

【プレイ回数カウントのルール】
・ゲームのプレイ回数を数える改良を行う場合は、変数名を必ず play_count にしてください。
・勝ち負けの累計を記録する場合は win_count、lose_count、draw_count を使ってください。
・記録用変数の初期化は、同じコードを再実行してもリセットされないようにしてください。
  例：
  if "win_count" not in globals():
      win_count = 0
・ゲームを1回プレイするたびに、該当する記録を += 1 してください。
・実行環境は win_count、lose_count、draw_count、play_count を同じコードの再実行時に保存・復元します。
・play_count がある場合、実行結果欄には実行環境が自動で「このコードでのプレイ回数：○回」と表示します。
・この表示をするためのprint文は、ゲーム側に重複して追加しないでください。
・コードを変更すると実行環境側で回数は自動的にリセットされます。
・回数カウントを希望されていない場合は、play_countを追加しないでください。
""",
}

# =========================================
# 💬 モードごとの会話履歴とゲーム進行状態を保存
# =========================================

if "messages" not in st.session_state:
    st.session_state.messages = []
if "pending_question" not in st.session_state:
    st.session_state.pending_question = None
if "game_step" not in st.session_state:
    st.session_state.game_step = 0
if "game_started" not in st.session_state:
    st.session_state.game_started = False
if "game_completed" not in st.session_state:
    st.session_state.game_completed = False
if "previous_mode" not in st.session_state:
    st.session_state.previous_mode = mode

empty_mode_state = {
    "messages": [],
    "pending_question": None,
    "game_step": 0,
    "game_started": False,
    "game_completed": False,
}

if "mode_states" not in st.session_state:
    st.session_state.mode_states = {
        st.session_state.previous_mode: {
            "messages": st.session_state.messages,
            "pending_question": st.session_state.pending_question,
            "game_step": st.session_state.game_step,
            "game_started": st.session_state.game_started,
            "game_completed": st.session_state.game_completed,
        }
    }

# モードを切り替えたら、直前のモードを保存して、新しいモードを復元する
if st.session_state.previous_mode != mode:
    st.session_state.mode_states[st.session_state.previous_mode] = {
        "messages": st.session_state.messages,
        "pending_question": st.session_state.pending_question,
        "game_step": st.session_state.game_step,
        "game_started": st.session_state.game_started,
        "game_completed": st.session_state.game_completed,
    }

    restored = st.session_state.mode_states.get(mode, empty_mode_state.copy())
    st.session_state.messages = restored["messages"].copy()
    st.session_state.pending_question = restored["pending_question"]
    st.session_state.game_step = restored["game_step"]
    st.session_state.game_started = restored["game_started"]
    st.session_state.game_completed = restored["game_completed"]
    st.session_state.previous_mode = mode

# =========================================
# 🤖 質問を処理する関数
# =========================================

def process_question(question):
    is_code = "\n" in question

    st.session_state.messages.append({
        "role": "user",
        "content": question,
        "is_code": is_code,
    })

    with st.chat_message("user"):
        if is_code:
            st.code(question, language="python")
        else:
            st.markdown(question)

    with st.chat_message("assistant"):
        with st.spinner("🐣 AI先生が考えています..."):
            answer = None
            game_modes = GAME_CURRICULUM.keys()

            if mode in game_modes:
                normalized = question.strip().lower()

                # 「スタート」で必ず最初のステップから開始
                if normalized in ["スタート", "すたーと", "はじめる", "始める", "開始"]:
                    st.session_state.game_step = 0
                    st.session_state.game_started = True
                    st.session_state.game_completed = False
                    answer = (
                        "🐼 いっしょにゲームを作ろう！何度でも最初から挑戦できるよ。\n\n"
                        + game_step_message(mode, 0)
                    )

                elif normalized in ["最初から", "やり直す", "もう一度", "リセット"]:
                    st.session_state.game_step = 0
                    st.session_state.game_started = True
                    st.session_state.game_completed = False
                    answer = "🔄 最初からやり直そう！\n\n" + game_step_message(mode, 0)

                elif not st.session_state.game_started:
                    answer = "🐣 準備OK！まずは **「スタート」** と送ってね。いつでも同じステップ1から始まるよ。"

                elif st.session_state.game_completed:
                    answer = "🎉 このゲームは完成しているよ！もう一度作るときは「スタート」と送ってね。"

                elif normalized in ["ヒント", "hint"]:
                    step = GAME_CURRICULUM[mode][st.session_state.game_step]
                    answer = f"💡 **{step['title']}のヒント**\n\n{step['hint']}"

                else:
                    step_index = st.session_state.game_step
                    step = GAME_CURRICULUM[mode][step_index]
                    is_final_step = step_index == len(GAME_CURRICULUM[mode]) - 1

                    assessment_prompt = f"""
あなたは小学生向けPython学習の採点役です。
学習者は固定カリキュラムの一つのステップに取り組んでいます。

【現在の課題】
{step['title']}
{step['task']}

【このステップで確認する内容】
{step['check']}

【正解例】
{step['code']}

【学習者の回答】
{question}

【判定ルール】
- 回答が課題を満たしている場合だけOKにする。
- コードの空白や引用符の種類など、意味が同じ小さな違いは許容する。
- 課題に必要なコードが不足している、または意味が違う場合はRETRYにする。
- 最終ステップでは、完成コードをコード入力エリアで実行できたと学習者が伝えた場合にOKにする。「完成」「実行できた」などの報告がない場合は、実行して結果を確認するよう促す。
- 先のステップの内容に進ませない。現在のステップだけを判定する。
- 小学生にも分かる、短く優しい日本語で理由や修正点を説明する。

必ず回答の1行目を次のどちらかにする：
[判定: OK]
[判定: RETRY]

OKの場合は、できた点を短く伝える。RETRYの場合は、どこを直せばよいかを一つずつ説明する。
判定行より前に文章を書かない。
"""
                    try:
                        response = client.models.generate_content(
                            model="gemini-3.5-flash-lite",
                            contents=assessment_prompt,
                            config=types.GenerateContentConfig(
                                thinking_config=types.ThinkingConfig(
                                    thinking_level="minimal"
                                )
                            ),
                        )
                        evaluation = response.text or "[判定: RETRY]\n回答が返ってこなかったよ。もう一度送ってね！"
                    except Exception as e:
                        error = str(e)
                        if "429" in error or "RESOURCE_EXHAUSTED" in error:
                            evaluation = "[判定: RETRY]\n⏳ AI先生の利用上限に達したみたい。少し待ってからもう一度送ってね。"
                        elif "503" in error or "UNAVAILABLE" in error:
                            evaluation = "[判定: RETRY]\n🚦 AI先生が混雑しているみたい。少し待ってからもう一度送ってね。"
                        elif "504" in error or "DEADLINE_EXCEEDED" in error:
                            evaluation = "[判定: RETRY]\n⌛ 時間がかかりすぎたよ。もう一度送ってね。"
                        else:
                            evaluation = "[判定: RETRY]\n💦 通信エラーが発生したよ。少し待ってからもう一度送ってね。"
                            print("Gemini API error:", error)

                    first_line = evaluation.splitlines()[0].strip()
                    feedback = "\n".join(evaluation.splitlines()[1:]).strip()

                    if first_line == "[判定: OK]":
                        if is_final_step:
                            st.session_state.game_completed = True
                            answer = (
                                "🎉 **ゲーム完成！おめでとう！**\n\n"
                                + (feedback or "最後までよくできました！")
                                + "\n\n自分で作ったゲームを何度も実行して遊んでみよう。もう一度作るときは「スタート」と送ってね！"
                            )
                        else:
                            st.session_state.game_step += 1
                            answer = (
                                "✅ **このステップはクリア！**\n\n"
                                + (feedback + "\n\n" if feedback else "")
                                + "次のステップに進もう！\n\n"
                                + game_step_message(mode, st.session_state.game_step)
                            )
                    else:
                        answer = (
                            "🔁 **もう少し！今のステップを続けよう。**\n\n"
                            + (feedback or "課題のコードをもう一度確認してみよう。")
                            + "\n\n順番は変わらないので、安心して取り組んでね。「ヒント」と送ってもいいよ。"
                        )

            else:
                try:
                    prompt = f"""
あなたは小学生高学年から中学生向けの
Pythonプログラミング学習支援チャットボットです。

【学習モード】
{mode}

【このモードの指示】
{instructions[mode]}

【共通ルール】
・やさしく、分かりやすい日本語を使う
・読みやすいように適度に改行する
・長い文章は箇条書きにする
・必要に応じて絵文字を使う
・一度に説明しすぎない
・学習者が自分で考えるのを助ける
・送られたPythonコードを確認する
・間違いがあれば理由と直し方を説明する
・APIキーなどの秘密情報を求めない

【これまでの会話】
"""
                    for message in st.session_state.messages[-8:]:
                        speaker = "学習者" if message["role"] == "user" else "AI先生"
                        prompt += f"\n{speaker}：\n{message['content']}\n"

                    response = client.models.generate_content(
                        model="gemini-3.5-flash-lite",
                        contents=prompt,
                        config=types.GenerateContentConfig(
                            thinking_config=types.ThinkingConfig(
                                thinking_level="minimal"
                            )
                        ),
                    )
                    answer = response.text or "回答が返ってきませんでした。もう一度試してね！"

                except Exception as e:
                    error = str(e)
                    if "429" in error or "RESOURCE_EXHAUSTED" in error:
                        answer = "⏳ APIの利用上限に達している可能性があります。\n\n少し時間をおいてから、もう一度試してね！"
                    elif "503" in error or "UNAVAILABLE" in error:
                        answer = "🚦 AI先生が混雑しているみたい。\n\n少し待ってから、もう一度試してね！"
                    elif "504" in error or "DEADLINE_EXCEEDED" in error:
                        answer = "⌛ 回答に時間がかかりすぎました。\n\nもう一度試してね！"
                    else:
                        answer = "💦 通信中にエラーが発生しました。\n\nしばらくしてからもう一度試してね。"
                        print("Gemini API error:", error)

        st.markdown(answer)

    st.session_state.messages.append({
        "role": "assistant",
        "content": answer,
        "is_code": False,
    })

# =========================================
# 💬 過去の会話を表示
# =========================================

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        if message.get("is_code", False):
            st.code(message["content"], language="python")
        else:
            st.markdown(message["content"])

# =========================================
# 📩 送信された質問があれば先に処理
# =========================================

if st.session_state.pending_question:
    pending = st.session_state.pending_question
    st.session_state.pending_question = None
    process_question(pending)

# =========================================
# 📝 質問入力欄
# =========================================

if mode == "Pythonに質問する":
    placeholder_text = "例：Pythonのif文の使い方を教えて！"
elif mode == "おみくじゲームを作る":
    placeholder_text = "「スタート」と入力して始めよう！"
elif mode == "じゃんけんゲームを作る":
    placeholder_text = "「スタート」と入力して始めよう！"
else:
    placeholder_text = "改良したいコードや追加したい機能を入力してね！"

with st.form("chat_form", clear_on_submit=True):
    question = st.text_area(
        "📝 質問・コードを入力",
        placeholder=placeholder_text,
        height=100,
    )

    submitted = st.form_submit_button(
        "🚀 送信する",
        use_container_width=True,
    )

if submitted:
    if question.strip():
        st.session_state.pending_question = question.strip()
        st.rerun()
    else:
        st.warning("質問を入力してね！")

# =========================================
# 🧹 会話リセット
# =========================================

if st.button("🧹 このモードの会話をリセット"):
    st.session_state.messages = []
    st.session_state.pending_question = None
    st.session_state.game_step = 0
    st.session_state.game_started = False
    st.session_state.game_completed = False
    st.session_state.mode_states[mode] = empty_mode_state.copy()
    st.session_state.editor_reset_versions[mode] += 1
    st.rerun()

# =========================================
# 🌟 フッター
# =========================================

st.markdown("""
<div style="
    text-align: center;
    color: #77718e;
    padding: 20px 8px;
    line-height: 1.9;
">
    🐼 🐸 🐰<br>
    <b>わくわく！Pythonラボ</b><br>
</div>
""", unsafe_allow_html=True)
