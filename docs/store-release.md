# ストアに出すまでの手順

App Store と Google Play に出すための準備の状態と、残りの作業をまとめます。ビルドは GitHub の「アプリのビルド」workflow が行います。

## できていること

- iPhone 版・Android 版のプロジェクト（Capacitor 7）と、GitHub でのビルド
- ゲーム本体はウェブ版の `index.html` 1 本だけ。`app/mkapp.py` がそこからアプリ用の `www/` を作る（PWA 用の設定を外し、書体と通信ライブラリを同梱し、招待リンクをウェブ版の URL にする）
- 書体（M PLUS Rounded 1c）を同梱。アプリは CPU 対戦なら外部と通信しない
- Android は Google Play の要件（新規アプリは Android 16・API 36 が対象）に合わせた。ゲームの画面がステータスバーやナビゲーションバーの下に隠れないよう、Capacitor の `adjustMarginsForEdgeToEdge` を `auto` にした
- Android の署名つき AAB を作る手順（下の Secrets を入れると動く）
- iPhone 版の TestFlight への送信（下の Secrets を入れると動く）
- プライバシーポリシー：`privacy.html`（公開先 https://matsumoto-euni.github.io/hanikamu-kaitaku/privacy.html ）

## 残りの作業（オーナー）

### 1. どのアカウントで出すかを決める

App Store は Apple Developer Program、Google Play は Play Console のアカウントが要ります。個人で出すか、会社のアカウントで出すかで、ストアに表示される販売元の名前が変わります。

アプリの ID は `io.github.matsumotoeuni.hanikamukaitaku` です。ストアに一度出すと変えられないので、変えるなら最初の提出の前に決めます。

### 2. iPhone 版：TestFlight まで

1. App Store Connect で、上の ID の App ID とアプリを作る（名前「ハニカム開拓」、主言語は日本語）
2. App Store Connect の API キー（App Manager 権限）を作る
3. このリポジトリの Secrets に次を入れる

| Secret | 中身 |
| --- | --- |
| `ASC_KEY_ID` | API キーの ID |
| `ASC_ISSUER_ID` | Issuer ID |
| `ASC_KEY_P8` | ダウンロードした `.p8` ファイルの中身 |
| `APPLE_TEAM_ID` | Apple Developer のチーム ID |

4. Actions →「アプリのビルド」→ Run workflow。TestFlight に届いたら実機で遊んで確かめる

### 3. Android 版：内部テストまで

1. アップロード用の署名鍵を作る（なくすと再発行の手続きが要るので、パスワードと一緒に 1Password などに保管する）

```
keytool -genkeypair -v -keystore upload.jks -alias upload -keyalg RSA -keysize 2048 -validity 10000
base64 -w0 upload.jks
```

2. このリポジトリの Secrets に次を入れる

| Secret | 中身 |
| --- | --- |
| `ANDROID_KEYSTORE_B64` | `upload.jks` を base64 にした文字列 |
| `ANDROID_KEYSTORE_PASSWORD` | 鍵ストアのパスワード |
| `ANDROID_KEY_ALIAS` | `upload` |
| `ANDROID_KEY_PASSWORD` | 鍵のパスワード |

3. workflow を回し、成果物 `hanikamu-android-release-aab` を Play Console の「内部テスト」に手でアップロードする（最初の 1 回は手でしか上げられない）
4. 個人のアカウントで新しく作った場合、製品版に出す前に 12 人以上・14 日間のクローズドテストが要る

### 4. ストアの掲載情報

下の下書きを使います。画面写真は iPhone 6.9 インチと、Android のスマホ用が要ります。iPhone 版は iPad でも動く設定なので、iPad 13 インチの画面写真も要ります（iPhone だけにするなら `TARGETED_DEVICE_FAMILY` を `1` にする）。

## 掲載文の下書き

- 名前：ハニカム開拓
- サブタイトル（30 字まで）：島を開拓して 10 点を目指すボードゲーム
- カテゴリ：ゲーム ＞ ボード
- 価格：無料
- サポート URL：https://github.com/matsumoto-euni/hanikamu-kaitaku/issues
- プライバシーポリシー URL：https://matsumoto-euni.github.io/hanikamu-kaitaku/privacy.html

説明文：

> 六角形のマスでできた島で、資源を集め、交換し、道や家を建てて 10 点を目指すボードゲームです。
>
> CPU 3 人を相手に、ひとりで遊べます。CPU の強さと速さは選べます。友達とのオンライン対戦は 2〜4 人で、アカウント登録はいりません。招待リンクか 5 文字の部屋コードを送るだけで、アプリを入れていない友達もブラウザから参加できます。空いた席には CPU が入ります。
>
> 途中でやめても、続きから再開できます。CPU 対戦はオフラインでも遊べます。

## 審査で聞かれること（回答案）

- App のプライバシー（Apple）：「データを収集しない」。開発者がデータを受け取るしくみがないため
- データ セーフティ（Google）：収集なし・共有なし。オンライン対戦の通信は暗号化（WebRTC）
- 年齢区分：お金を賭けるしくみはない。ユーザーどうしのやりとりは、部屋コードを知る相手とのプレイヤー名（8 文字まで）とゲーム操作だけで、チャットはない。盗賊の場面の表示が暴力の描写に当たるかは、実機の画面を見て答える
- 暗号の輸出規制：標準の暗号だけを使うので対象外（`ITSAppUsesNonExemptEncryption` は `false` 設定済み）
- 審査メモ（Apple）：「アカウント不要です。最初の画面の『CPUと対戦』ですぐに遊べます。オンライン対戦は 2 台目の端末かブラウザで https://matsumoto-euni.github.io/hanikamu-kaitaku/ を開き、部屋コードで参加できます」

## 気をつけること

- 呼び名：盤面の作りと、開拓地・都市・街道・盗賊・発展カード・最大騎士力・最長交易路といった呼び名は、既存の有名なボードゲームの日本語版と同じです。ルールそのものは権利の対象になりにくい一方、Apple の審査は他社の作品に似せたアプリを拒否することがあります（App Store Review Guidelines 4.1・5.2）。権利者からの申し立てで公開後に取り下げになる例もあります。提出の前に、呼び名を独自のものに変えるかを決めます
- オンライン対戦は PeerJS の無料の公開サーバーに頼っています。止まるとオンライン対戦だけが使えなくなります。利用者が増えたら自前の仲介サーバー（PeerServer）を立てます
- ウェブ版を更新すると、次のアプリのビルドにも自動で入ります。アプリ版を出し直すには、workflow を回して TestFlight／Play Console に上げ直します
