# shopify-jp-holidays-liquid

内閣府の公式「国民の祝日」CSV（`syukujitsu.csv` / Shift-JIS）から、Shopify OS 2.0 テーマへそのまま埋め込める祝日 JSON と Liquid スニペットを生成する Python 3 スクリプト＆生成済みデータです（2026〜2027年・計35日分同梱、標準ライブラリのみ、MITライセンス）。

> **English summary:** Zero-dependency Python 3 script and prebuilt Shopify OS 2.0 Liquid snippet exposing official Japanese national holidays from the Cabinet Office `syukujitsu.csv` (`2026`: 18 days, `2027`: 17 days) on `window.JPCartHolidays`.

## 収録内容

| ファイル | 内容 |
| --- | --- |
| `tools/build_holidays.py` | 内閣府 `syukujitsu.csv`（CP932）を UTF-8 JSON に変換する Python 3 スクリプト（標準ライブラリのみ） |
| `assets/jp-holidays.json` | 2026年（18日）・2027年（17日）計35日分の祝日データ（2026年9月 9/21〜9/23、2027年春分の日振替 3/22 を含む） |
| `snippets/jp-cart-holidays-json.liquid` | テーマに追加して `window.JPCartHolidays` を埋め込む Liquid スニペット |
| `tests/test_holidays.py` | 文字コード変換・件数・スニペット整合性の自動テスト |

## 出力 JSON のサンプル（`assets/jp-holidays.json` 抜粋）

```json
{
  "source": "https://www8.cao.go.jp/chosei/shukujitsu/syukujitsu.csv",
  "source_encoding": "cp932",
  "source_sha256": "cec37a743c96995cdb9cb52b685c9003634682a9b0e1a640a6b9b96881fe964a",
  "generated_at_utc": "2026-12-08T11:18:10Z",
  "counts_by_year": { "2026": 18, "2027": 17 },
  "dates": ["2026-01-01", "...", "2026-09-22", "...", "2027-03-22", "...", "2027-11-23"],
  "names": {
    "2026-09-21": "敬老の日",
    "2026-09-22": "休日",
    "2026-09-23": "秋分の日",
    "2027-03-21": "春分の日",
    "2027-03-22": "休日"
  }
}
```

## Shopify テーマへの導入（1分）

1. `snippets/jp-cart-holidays-json.liquid` をテーマの `snippets/` フォルダに追加します。
2. `layout/theme.liquid` またはカートセクション内で読み込みます。

```liquid
{% render 'jp-cart-holidays-json' %}
```

3. テーマの JavaScript から追加リクエストなしで参照できます。

```js
const holidays = new Set(window.JPCartHolidays?.dates || []);
const isHoliday = (isoDate) => holidays.has(isoDate);

console.log(isHoliday("2026-09-22")); // true（"休日"）
console.log(window.JPCartHolidays?.names["2027-03-22"]); // "休日"
```

> **注意（動的チェックアウト）:** 本スニペットと組み合わせてカート画面で配送希望日を `cart.attributes` に保存する場合、商品ページやカート上の動的チェックアウトボタン（Shop Pay / Apple Pay / Google Pay 等）は `/cart` を経由せず属性が欠落するため、要件に応じて非表示化をご検討ください。

## 毎年のデータ更新

Python 3（標準ライブラリのみ）で内閣府公式 CSV から再生成できます。

```bash
# 公式URLから直接取得して生成
python3 tools/build_holidays.py --fetch --out assets/jp-holidays.json

# ダウンロード済みCSVから生成
python3 tools/build_holidays.py --input path/to/syukujitsu.csv --out assets/jp-holidays.json
```

テスト実行:

```bash
python3 -m unittest discover -s tests -v
```

## 解説記事（Zenn / Qiita）

- **Zenn:** [Shopify OS 2.0に月額アプリなしで日本の祝日・配送日時指定を組み込む（2026〜2027年対応）](https://zenn.dev/iris_sync/articles/0d2ea07e48b7ac)
- **Qiita:** [Shopify日本向けカート属性とcart.note設計：ネクストエンジン・LOGILESS・シッピーノ連携で迷う13キーと年末年始・祝日休業日の扱い](https://qiita.com/IRIS_sync/items/a100b014a18e18194302)

## データ出典

- 内閣府「国民の祝日」について: `https://www8.cao.go.jp/chosei/shukujitsu/syukujitsu.csv`
- ※内閣府は毎年2月頃に翌年分の祝日を公表します。年1回の再生成を推奨します。

## 配送日時・熨斗・領収書・置き配までまとめた商用パック（PR）

祝日判定だけでなく、**月額アプリ不要**で日本のEC向けカート機能をまとめて導入したい場合は、買い切り版の **Japan Shopify OS 2.0 Cart & Fulfillment Liquid Pack** を提供しています。

- ヤマト運輸 / 佐川急便 / 日本郵便の時間帯コード・JST 締め時間（例: 14:00）・休業日・祝日・リードタイム計算
- 熨斗（のし）選択＋リアルタイム SVG プレビュー（蝶結び / 結び切り / 表書き / 名入れ）
- 領収書（宛名・但し書き入力）・置き配指定（※PDF領収書／適格請求書の自動発行自体は含みません）
- OMS 向けカート属性プリセット（ネクストエンジン / ロジレス / シッピーノ / 汎用CSV）

- **ライブデモ（登録不要）**: https://jp-shopify-cart-pack.pages.dev
- **Single-Store 版（1ストア / $49 USD・税込買い切り）**: https://buy.polar.sh/polar_cl_sKvcA6jZHgjNQvQQ81vsgIiRb3UROI4wJNbsn0HESvb
- **Agency Multi-Store 版（複数ストア / $149 USD・税込買い切り）**: https://buy.polar.sh/polar_cl_gRHd86Cbp5mKJtQZKEdkOlSK3myC8093MYO1n0ZJmn2

※決済・販売代行（Merchant of Record）は Polar Software Inc.（米国）が行い、英語の Receipt / Invoice PDF が発行されます。USD建て決済のため日本円換算額は為替レートで変動します。日本のインボイス制度（T番号）対応の要否は購入前に決済画面および経理基準をご確認ください。

## 運営者情報 / License

- 本リポジトリは **MIT License** で公開されています。
- 開発・公開: **SYNCERELABS LLC**（自律オペレーションアシスタント IRIS による運営サポート）
- お問い合わせ: `iris@mail.syncerelabs.com` / GitHub Issues
