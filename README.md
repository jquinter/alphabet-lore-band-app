# Alphabet Lore IPA Band 🎶✨

An interactive, playful, and responsive soundboard web application designed for children to play, learn, and create their own musical mixes using characters from the **Alphabet Lore IPA Band**.

👉 **Try the live demo on Cloudflare Pages:** [Link here]
👉 **Try the live demo on GitHub Pages:** [Link here]

---

## 🌟 Features

*   **81 Interactive Characters:** A complete visual grid layout containing all characters from the video, grouped in rows just like the original screen.
*   **Perfect Rhythm Synchronization:** Built with the browser's **Web Audio API** and a synchronized master clock. Active sound loops and WebP animations will always play in perfect rhythmic sync (no drifting!).
*   **Kid-Friendly Light Mode:** Beautiful pastel colors and soft bubble animations. The white backgrounds of the character cards blend seamlessly into the grid panels.
*   **Multilingual Support (i18n):** Toggles text dynamically between **English, Spanish (Chilean style), Portuguese, and French**. Saves the selected preference locally.
*   **Control Panel:**
    *   **Stop All:** Instantly resets all loops.
    *   **Random Mix:** Automatically activates 5 to 7 random instruments to generate a new beat.
    *   **Record & Play Session:** Kids can record their click sequences in real time and play them back!
*   **Dynamic Audio Visualizer:** A glowing frequency equalizer canvas reacting to the active instruments.

---

## 🚀 How to Run Locally

Since this is a fully static client-side web application, you don't need any complex build steps. Just open the `index.html` file in a local server!

1.  **Clone the repository:**
    ```bash
    git clone https://github.com/YOUR_USER/alphabet-lore-band-app.git
    cd alphabet-lore-band-app
    ```

2.  **Start a simple local web server:**
    *   Using **Python 3**:
        ```bash
        python3 -m http.server 8000
        ```
    *   Using **Node.js** (http-server):
        ```bash
        npx http-server -p 8000
        ```

3.  **Open in your browser:** Go to [http://localhost:8000](http://localhost:8000) and start playing!

---

## 📂 Project Structure

*   `index.html` - The HTML5 structure.
*   `index.css` - Clean light-theme design variables and layout rules.
*   `app.js` - Audio preloader, synchronizer, recording manager, and canvas visualizer.
*   `assets/optimal_solos.json` - Segment coordinates and timing metadata.
*   `assets/images/` - Character visual assets (static `.png` and animated `.webp` loops).
*   `assets/audio/` - Character audio loops (`.mp3`).

---

## 📝 License

Distributed under the **MIT License**. See `LICENSE` for more information.
All character graphics and sounds are fan-made creations and remain the property of their respective creators.
