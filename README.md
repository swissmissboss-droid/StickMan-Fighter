# StickMan Fighter

Play the game: **https://swissmissboss-droid.github.io/StickMan-Fighter/**

This repository hosts the single-file StickMan MMA browser game using GitHub Pages.

## Publishing

GitHub Actions builds the website by decoding `game.html.gz.b64` into `index.html`, then deploys it to GitHub Pages whenever a change is pushed to `main`.

For the first deployment, set the Pages publishing source once:

1. Open this repository's **Settings**.
2. Select **Pages** in the sidebar.
3. Under **Build and deployment**, set **Source** to **GitHub Actions**.

After that, pushes to `main` publish the site automatically.
