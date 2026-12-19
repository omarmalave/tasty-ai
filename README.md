# TastyAI

TastyAI helps you decide what to cook. Describe a meal in English or Spanish, compare recipes, then narrow the choices without repeating yourself.

[Download the walkthrough](https://raw.githubusercontent.com/omarmalave/tasty-ai/main/docs/TastyAI-720p.mp4) · MP4 · 720p · 6 min 7 sec · 13 MB · English narration and subtitles

> I’d like an Italian dinner with fewer carbs.
>
> Can I make any of those in under 30 minutes?
>
> How long does the first one take compared with the second?
>
> Let’s make the second one.

In the hosted chat, the assistant opens the selected recipe with ingredients, step-by-step instructions, its RecipeNLG source ID and an AI-generated illustration. When you like a dish, save it in your browser and choose **More like this** next time.

## What the recommendations mean

TastyAI searches 2,231,142 RecipeNLG records. A time limit excludes recipes with unknown durations. **≈** marks an estimate that includes preparation. Dietary labels come from recipe text and cannot establish exact nutrients or allergen safety.

## Explore the project

- [Using TastyAI](DEMO.md) covers search, comparisons and saved meals.
- [Architecture](ARCHITECTURE.md) explains how the agents, tools and memory work together.
- [Development](DELIVERY.md) covers setup, testing and deployment.
- [Data profile](PROFILING.md) documents the source and its limitations.
- [Current specifications](openspec/specs) describe the behavior and link to verification commands. The [change archive](openspec/changes/archive) records how those decisions evolved.
