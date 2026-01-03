# Picture ELO Ranking

If you have a handful (say up to 20) pictures and want to create a stack ranking of them by pairwise comparisons, you can use the following apps.

Here are some pictures of the fireworks and I wanted to get a ranking of them. You are presented two images and can then determine which one you prefer.

![](docs/Bildschirmfoto_20260103_170347.png)

In the end you can rename all the images such that they are ordered.

Run with this:

```bash
uv run python main.py -- *.jpg
```

This app has been completely coded by Google Gemini, using 732k tokens with `gemini-2.5-pro`, 292k tokens with `gemini-2.5-flash` and 39k tokens with `gemini-2.5-flash-lite`.