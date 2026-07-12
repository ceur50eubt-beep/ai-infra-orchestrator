# AI-Infra-Orchestrator: Self-Healing IaC Engine

AI自律駆動時代を見据えた、マルチクラウド・インフラストラクチャの動的オーケストレーター。

## 🤖 概要
IaC（Terraform）の実行エラーをリアルタイムにセンサーがキャプチャし、LLM（Gemini 2.5 Flash）が自己デバッグ・自己修復を繰り返す「自律型レジリエンス」のプロトタイプです。

## 🏛️ アーキテクチャ思想：職務分掌 (SoD)
本プロダクトは、AIの暴走を防ぐため、静的なセキュリティ境界を定義する「Blueprint層（インフラ法律）」と、動的な実行を司る「Orchestrator層（執行）」を物理的に分離しています。
AIに自分自身の制約（ガバナンス）を破壊させない、セキュアなAI-IaC連携アーキテクチャを実証しています。

## 🛠️ 主な機能
- **Autonomous Debugging**: `terraform plan` の失敗を検知し、Geminiが原因を特定。
- **Auto-Healing**: `backend.tf` 等の構成ファイルを自動修正。
- **Defensive Parsing**: AI特有のMarkdown出力を自動トリミングし、構文エラーを防止。
- **Context Awareness**: 現在のコード状態とエラー履歴をAIにフィードバック（リフレクション）。

## ⚙️ 実行方法
1. インフラ層（Blueprint）のパスを環境変数 `TF_BLUEPRINT_DIR` に設定。
2. `GEMINI_API_KEY` を設定。
3. `python python_agent/agent.py` を実行。
