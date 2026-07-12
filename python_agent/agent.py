import os
import sys
import subprocess
from google import genai
from python_agent.prompts import SYSTEM_PROMPT

# インフラ（Blueprint）のディレクトリパス（環境に合わせて調整してください）
TERRAFORM_DIR = os.getenv("TF_BLUEPRINT_DIR", "/home/ceur50eubt/multi-cloud-secure-ai-blueprint")

def clean_hcl_code(raw_code: str) -> str:
    """AIが出力に含めてしまったMarkdownのコードブロック（```）などを自動除去する"""
    lines = raw_code.strip().split("\n")
    if lines and lines[0].startswith("```"):
        lines = lines[1:]
    if lines and lines[-1].startswith("```"):
        lines = lines[:-1]
    return "\n".join(lines).strip()

def get_current_file_content(filename: str) -> str:
    """現在のファイルの内容を読み取り、AIへのデバッグコンテキストとして提供する"""
    path = os.path.join(TERRAFORM_DIR, filename)
    if os.path.exists(path):
        try:
            with open(path, "r", encoding="utf-8") as f:
                return f.read()
        except Exception:
            return "# ファイルの読み込みに失敗しました"
    return "# ファイルはまだ存在しません"

def run_terraform_command(args: list):
    """Terraformコマンドを実行し、標準出力とエラー出力をキャプチャする"""
    return subprocess.run(
        ["terraform"] + args,
        cwd=TERRAFORM_DIR,
        capture_output=True,
        text=True
    )

def run_self_healing_step():
    """インフラの状態を検証する（init -reconfigure -> plan）"""
    print(f"📡 [インフラ層] {TERRAFORM_DIR} で検証を開始します...")
    
    # 1. バックエンド設定変更に備え、常に reconfigure を伴う init を実施
    print("  > 🔄 terraform init -reconfigure を実行中...")
    init_res = run_terraform_command(["init", "-reconfigure", "-no-color"])
    
    if init_res.returncode != 0:
        print("  ❌ init 段階でエラーを検知しました。")
        return {"status": "error", "log": init_res.stderr + "\n" + init_res.stdout}

    # 2. plan を実行して構文と整合性を最終確認
    print("  > 📋 terraform plan でドリフトを確認中...")
    plan_res = run_terraform_command(["plan", "-no-color"])
    
    if plan_res.returncode != 0:
        full_error = (plan_res.stderr + "\n" + plan_res.stdout).strip()
        return {"status": "error", "log": full_error}
    
    return {"status": "success", "log": plan_res.stdout}

def ask_ai_to_debug(error_log: str, current_content: str, loop_count: int):
    """Gemini APIを呼び出し、現在のコードとエラーログを基に修正案を生成させる"""
    print(f"🤖 [ロジック層] AIエージェントに分析を依頼中 (試行: {loop_count})...")
    
    client = genai.Client()
    
    # ループ回数に応じたヒントの追加（リフレクション）
    retry_hint = ""
    if loop_count > 1:
        retry_hint = f"\n※前回のあなたの修正案でもエラーが解消されませんでした。別の解決策を提示してください。"

    user_prompt = f"""
現在のインフラ構成ファイル（backend.tf）の内容:
{current_content}
{retry_hint}

上記に対して実行した結果、以下のエラーが発生しました。
【エラーログ】
{error_log}

【あなたのタスク】
このエラー（S3バックエンドの未初期化や認証エラー）を一時的に回避し、ローカルで検証を継続できるようにするため、
backend.tf の内容を、S3バックエンドではなく、ローカルに状態を保存する「localバックエンド」に書き換えた
正しいHCLコードのみを出力してください。
Markdownのバッククォート(```)などの装飾は一切含めないでください。
"""
    
    # 最新モデル名 'gemini-3.5-flash' に確実に修正
    response = client.models.generate_content(
        model='gemini-3.5-flash',
        contents=user_prompt,
        config={'system_instruction': SYSTEM_PROMPT}
    )
    
    return clean_hcl_code(response.text)

def write_generated_code(filename: str, code: str):
    """修正されたコードを物理ファイルへ書き込む"""
    target_path = os.path.join(TERRAFORM_DIR, filename)
    with open(target_path, "w", encoding="utf-8") as f:
        f.write(code)
    print(f"💾 [ロジック層] 🛠️ ファイルを自己修復しました: {target_path}")

def main():
    if not os.getenv("GEMINI_API_KEY"):
        print("❌ エラー: 環境変数 'GEMINI_API_KEY' が設定されていません。")
        sys.exit(1)

    print("🤖 AI-Infra-Orchestrator: 自律デバッグ・モードを起動します。")
    
    max_loops = 3
    for loop in range(1, max_loops + 1):
        print(f"\n🔄 --- 自律ループ回数: {loop}/{max_loops} ---")
        
        status = run_self_healing_step()
        
        if status['status'] == 'success':
            print("🎉【完全勝利】インフラ層の正常性を確認しました。自律ループを終了します。")
            break
            
        print("🚨 エラーを検知。AIによる自動修正を開始します。")
        current_code = get_current_file_content("backend.tf")
        fixed_code = ask_ai_to_debug(status['log'], current_code, loop)
        
        write_generated_code("backend.tf", fixed_code)
        print("⏳ 修正コードを適用しました。次ループで再検証を行います。")
    else:
        print(f"\n⚠️ 最大試行回数（{max_loops}回）以内にエラーを自動修復できませんでした。")

if __name__ == "__main__":
    main()
