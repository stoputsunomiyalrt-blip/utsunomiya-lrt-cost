「LRTのお金の見える化」GitHub Pages 掲載用（再作成版）

1. このZIPをWindowsで「すべて展開」する。
2. 中の index.html、population.json、scripts フォルダー、.github フォルダーを GitHub のリポジトリ直下へアップロードする。
   隠しフォルダー .github も必ず含めること。ZIPそのものをアップロードしない。
3. Commit changes で保存する。
4. Settings > Pages > Build and deployment > Deploy from a branch > main / (root) > Save を設定する。
5. Actions タブで Update Utsunomiya population を選び、Run workflow を初回実行する。
6. GitHub Actions の「Settings > Actions > General > Workflow permissions」が Read and write permissions であることを確認する。

注意：
- 現在の初期人口 509,453人（2026年10月1日）は推計人口を使った暫定表示。住民基本台帳人口とは異なる。
- 自動取得が成功すると住民基本台帳人口に切り替わる。まだ自動取得のGitHub上での成功は検証していない。
- 自動更新されるのは人口。LRT事業費（東側739億円／西側762億円、税込）は現時点の設定値で、改定時はindex.htmlの数値変更が必要。
- 市民1人当たり換算は実際の個人税負担額を示すものではない。
- 公式人口の公表元：https://catalog.city.utsunomiya.tochigi.jp/dataset/juuminkihondaichoujinkou
