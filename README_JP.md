# Cinemetrics ツールキット

このツールキットは、映画や動画ファイルの映像、音声、色彩、動きなどを分析し、可視化するためのPythonスクリプト群です。
Python 3.11以上で動作するように改修されています。

## 必要条件

*   Python 3.11以上
*   以下のライブラリ（`requirements.txt`に含まれています）:
    *   numpy
    *   opencv-python
    *   matplotlib
    *   scipy
    *   nltk

### インストール

```bash
pip install -r requirements.txt
```

初回実行時に、`nltk`のデータセット（movie_reviews, stopwords, punkt）が自動的にダウンロードされます。

## 使い方

すべてのスクリプトは、基本的に **プロジェクトディレクトリ** を引数として実行します。

### 1. プロジェクトの作成

まず、分析したい動画ファイルを指定してプロジェクトを作成します。

```bash
python 01_1_new-project.py /path/to/your/movie.mp4
```

これにより、`projects/` ディレクトリ内に動画名に基づいたフォルダが作成され、初期設定ファイル `project.xml` が生成されます。

### 2. ショット検出 (Shot Detection)

動画のカット変わり（ショット）を検出します。

```bash
python 02_1_shot-detection.py projects/movie_name
```

*   `shot_snapshots/` フォルダにショットごとのサムネイルが保存されます。

検出が終わったら、ショット情報を整理します。

```bash
python 02_2_save-shots.py projects/movie_name
```

*   `shots.txt` が生成されます。これにはショットの開始・終了フレーム情報が含まれます。

### 3. スリットスキャンと静止画抽出

各ショットのスリットスキャン（時間軸に沿った画像の生成）を行います。

```bash
python 02_3_shot-slitscan.py projects/movie_name
```

*   `shot_slitscans/` に画像が生成されます。

また、動画全体から等間隔で100枚の静止画を抽出することもできます。

```bash
python 02_5_100-stills.py projects/movie_name
```

*   `100_stills/` に保存されます。

### 4. 色彩分析 (Color Analysis)

各ショットの主要な色を抽出します。

```bash
python 03_1_shot-colors.py projects/movie_name
```

*   `shot_colors/` に各ショットのカラーパレット画像が生成されます。

次に、これらをまとめて全体のカラーバーを生成します。

```bash
python 03_2_shot-colors_avg.py projects/movie_name
```

*   `shot_colors/result.png` に全体のカラーバーが保存されます。

さらに、色を量子化して分析します。

```bash
python 03_3_movie-colors.py projects/movie_name
```

*   `shot_colors/_RESULT.png` と `shot_colors/colors.txt` が生成されます。

**チャプターごとの色分析（オプション）**
もしチャプター情報（`chapters.txt`）があれば、チャプターごとの色分析も可能です。
`chapters.txt` がない場合は、以下を実行して `project.xml` の開始・終了フレームからデフォルトのチャプターファイルを生成できます。

```bash
python 03_4_adjust-chapters.py projects/movie_name
```

その後、チャプターごとの色分析を実行します。

```bash
python 03_5_chapter-colors.py projects/movie_name
```

### 5. 動きの分析 (Motion Analysis)

映像内の動きの量を分析します。

```bash
python 04_1_motion.py projects/movie_name
```

*   `motion/` フォルダに動きの可視化画像が生成されます。
*   `motion.txt`, `motion_shot-avg.txt` に数値データが保存されます。

結果を1枚の画像にまとめます。

```bash
python 04_2_sort_motion_spectrum.py projects/movie_name
```

*   `motion/downsampled/result.png` などが生成されます。

### 6. 音声と統計情報の分析

**音声分析**
音声分析を行うには、プロジェクトフォルダ内に `audio.wav` が必要です。
動画ファイルから音声を抽出して `projects/movie_name/audio.wav` として配置してください（ffmpegなどを使用）。

音声を動画の開始・終了フレームに合わせてトリミングします。

```bash
python 05_1_trim-audio.py projects/movie_name
```

*   `audio_trimmed.wav` が生成されます。

音声の波形（音量）を分析します。

```bash
python 05_2_audio.py projects/movie_name
```

*   `smooth_audio.txt` と `audio_plot.png` が生成されます。

**統計情報のプロット**
ショットの長さ、動き、音声などの統計情報をグラフ化します。

```bash
python 06_1_plot_statistics.py projects/movie_name
```

*   `plots/` フォルダに `trends.png` (トレンド), `radar.png` (レーダーチャート) などが保存されます。

**字幕の感情分析（オプション）**
プロジェクトフォルダ内に `subtitles.txt`（英語の字幕テキストファイル）があれば、感情分析を行えます。

```bash
python 06_2_subtitle_sentiment.py projects/movie_name
```

## 出力ファイルの構成

プロジェクトフォルダ (`projects/movie_name/`) 内には以下のフォルダ・ファイルが生成されます。

*   `project.xml`: プロジェクト設定ファイル
*   `shots.txt`: ショット情報
*   `shot_snapshots/`: ショットのサムネイル画像
*   `shot_slitscans/`: スリットスキャン画像
*   `shot_colors/`: 色彩分析画像
*   `motion/`: 動き分析画像
*   `plots/`: 統計グラフ
*   `100_stills/`: 抽出された静止画
*   `chapters/`: チャプターごとの画像（実行した場合）
