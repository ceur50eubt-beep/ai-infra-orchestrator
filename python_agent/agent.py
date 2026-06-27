# python_agent/agent.py
import os
import sys
import subprocess
from google import genai
from prompts import SYSTEM_PROMPT

# インフラ（Blueprint）のディレクトリパス
TERRAFORM_DIR = os.getenv("TF_BLUEPRINT_DIR", "/home/ceur50eubt/multi-cloud-secure-ai-blueprint")

def run_terraform_plan():
    """インフラ層で terraform plan を実行し、結果とログをキャプチャする"""
    print(f"\n📡 [インフラ層] {TERRAFORM_DIR} で terraform plan を検証中...")
    
    result = subprocess.run(
        ["terraform", "plan", "-no-color"],
        cwd=TERRAFORM_DIR,
        capture_output=True,
        text=True
    )
    
    if result.returncode != 0:
        # エラーログを結合して返す
        full_error = (result.stderr + "\n" + result.stdout).strip()
        return {"status": "error", "log": full_error}
    
    return {"status": "success", "log": result.stdout}

def write_generated_code(filename: str, code: str):
    """AIが自己デバッグした修正コードを、インフラリポジトリへ自動書き込みする"""
    target_path = os.path.join(TERRAFORM_DIR, filename)
    with open(target_path, "w", encoding="utf-8") as f:
        f.write(code)
    print(f"💾 [ロジック層] 🛠️ AIが修正したコードを配置しました: {target_path}")

def ask_ai_to_debug(error_log: str):
    """Gemini APIを呼び出し、エラーログを基に修正コードを生成させる"""
    print("🤖 [ロジック層] AIエージェントにエラーログをフィードバック中...")
    
    # 環境変数からGEMINI_API_KEYを自動読み込みしてクライアント初期化
    client = genai.Client()
    
    # AIへの指示（プロンプト）の組み立て
    user_prompt = f"""
    現在のインフラ検証で以下のエラーが発生しました。
    
    【エラーログ】
    {error_log}
    
    【あなたのタスク】
    このエラー（バックエンド未初期化、またはクレカ/認証情報不足）をローカル環境の検証用として一時的に回避するため、
    backend.tf の内容を、S3バックエンドではなく、ローカルに状態を保存する「localバックエンド」に書き換えた
    正しいTerraformコード（HCL）を生成してください。
    
    ※出力は「backend.tf」にそのまま上書きできる純粋なHCLコードのみとしてください。
    """
    
    # 2026年現在の超高速・高性能モデル gemini-2.5-flash を指定
    response = client.models.generate_content(
        model='gemini-2.5-flash',
        contents=user_prompt,
        config={'system_instruction': SYSTEM_PROMPT}
    )
    
    return response.text

def main():
    if not os.getenv("GEMINI_API_KEY"):
        print("❌ エラー: 環境変数 'GEMINI_API_KEY' が設定されていません。")
        sys.exit(1)

    print("🤖 AI-Infra-Orchestrator 自律デバッグモード起動。")
    
    # 最大3回まで自己デバッグループを回す設定（無限ループ防止）
    max_loops = 3
    for loop in range(1, max_loops + 1):
        print(f"\n🔄 --- 自律ループ回数: {loop}/{max_loops} ---")
        
        # 1. 現在のインフラの状態をチェック
        status = run_terraform_plan()
        
        # 2. 成功ならループを抜ける
        if status['status'] == 'success':
            print("🎉【完全勝利】インフラ層のすべてのエラーが修正され、正常化しました！")
            break
            
        # 3. エラーならAIにデバッグさせる
        print("🚨 エラーを検知しました。AIによる自動修正プロセスを開始します。")
        
        # AIにエラーを食わせて、修正コード（backend.tfの新しい中身）を生成させる
        fixed_code = ask_ai_to_debug(status['log'])
        
        # 4. 生成されたコードでインフラ層のファイルを自動上書き！
        write_generated_code("backend.tf", fixed_code)
        
        print("⏳ 修正コードの適用が完了しました。次ループで再検証を行います。")
    else:
        print(f"\n⚠️ 指定回数（{max_loops}回）以内にエラーを完全自動修復できませんでした。")

if __name__ == "__main__":
    main()
