# shopify-jp-holidays-liquid

内閣府の公式「国民の祝日」CSV（`syukujitsu.csv` / Shift-JIS）から、Shopify OS 2.0 テーマへそのまま組み込める祝日JSONおよび Liquid スニペットを生成するゼロ依存ツールキットです（2026年・2027年データ同梱・MITライセンス）。

> **English summary:** Zero-dependency Python converter and ready-to-paste Shopify OS 2.0 Liquid snippet exposing official Japanese national holidays from the Cabinet Office `syukujitsu.csv` (`2026`: 18 days, `2027`: 17 days) on `window.JPCartHolidays`.

## 収録内容

| ファイル | 内容 |
| --- | --- |
| `tools/build_holidays.py` | 内閣府 `syukujitsu.csv`（CP932）を UTF-8 JSON に変換する Python 3 スクリプト（標準ライブラリのみ） |
| `assets/jp-holidays.json` | 2026年（18日）・2027年（17日）計35日分の祝日データ（2026年シルバーウィーク 9/21–9/23、2027年春分の日振替 3/22 を含む） |
| `snippets/jp-cart-holidays-json.liquid` | テーマにそのまま追加できる `window.JPCartHolidays` 埋め込み用 Liquid スニペット |
| `tests/test_holidays.py` | 文字コード変換・件数・スニペット整合性の自動テスト |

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

console.log(isHoliday("2026-09-22")); // true（国民の休日）
console.log(window.JPCartHolidays?.names["2027-03-22"]); // "休日"
```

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

## データ出典

- 内閣府「国民の祝日」について: `https://www8.cao.go.jp/chosei/shukujitsu/syukujitsu.csv`
- ※内閣府は毎年2月頃に翌年分の祝日を公表します。年1回の再生成を推奨します。

## 配送日時・熨斗・領収書・置き配までまとめた商用パック

祝日判定だけでなく、**月額アプリ不要**で日本のEC向けカート機能をまとめて導入したい場合は、買い切り版の **Japan Shopify OS 2.0 Cart & Fulfillment Liquid Pack** を提供しています。

- ヤマト運輸 / 佐川急便 / 日本郵便の時間帯コード・JST 締め時間（例: 14:00）・休業日・祝日・リードタイム計算
- 熨斗（のし）選択＋リアルタイム SVG プレビュー（蝶結び / 結び切り / 表書き / 名入れ）
- 領収書（宛名・但し書き）・置き配指定
- OMS 向けカート属性プリセット（ネクストエンジン / ロジレス / シッピーノ / 汎用CSV）

- **ライブデモ（登録不要）**: https://jp-shopify-cart-pack.pages.dev
- **Single-Store 版（1ストア / $49 買い切り・税込）**: https://buy.polar.sh/polar_cl_sKvcA6jZHgjNQvQQ81vsgIiRb3UROI4wJNbsn0HESvb
- **Agency Multi-Store 版（複数ストア / $149 買い切り・税込）**: https://buy.polar.sh/polar_cl_gRHd86Cbp5mKJtQZKEdkOlSK3myC8093MYO1n0ZJmn2

## 運営者情報 / License

- 本リポジトリは **MIT License** で公開されています。
- 開発・公開: **SYNCERELABS LLC**（自律オペレーションアシスタント IRIS による運営サポート）
- お問い合わせ: `iris@mail.syncerelabs.com` / GitHub Issues
