# Gallery: every look, its name and its prompt

Find a picture you like, then copy the prompt under it into your AI coding assistant (opened in this folder) and change the topic. The name in `code` is what you write as `"template"` in a scene sheet. In a real video the times come from your voice: write `"@word"` instead of a number and the animation lands on that word ([docs/SCENE_SHEET.md](docs/SCENE_SHEET.md)).

Every scene also works as a vertical Short. All names, numbers and people in these examples are made up or common knowledge.

**Jump to:** [Combinations](#combinations) · [Charts and numbers](#charts-and-numbers) · [Story and people](#story-and-people) · [Places and documents](#places-and-documents) · [Explaining ideas](#explaining-ideas) · [Words on screen](#words-on-screen) · [Money and markets](#money-and-markets)

## Combinations

A good video mixes looks. These four recipes are a safe start. 450 more scenes: [SCENES.md](SCENES.md).

### Money Short: hook, story, proof, rule

<img src="gallery/combo_money_short.webp" width="260" alt="Money Short: hook, story, proof, rule">

Punch line → characters → numbers → one big number. The recipe for most Shorts.

Scenes: `punch_lines` → `story_stage` → `versus_split` → `figure_card`

**Prompt**

> Make a 25 second vertical Short about small daily costs. Open with a punch line, then a boy and his grandma talk in the shop, then compare daily and weekly coffee with coin columns, then end on the one number to remember. Every picture changes on the word it belongs to, and the cuts are camera moves.

### Documentary: map, place, person, paper

<img src="gallery/combo_documentary.webp" width="560" alt="Documentary: map, place, person, paper">

Where → what it looked like → who → the proof. The opening of a long video.

Scenes: `map_fly` → `place_card` → `person_reveal` → `document_3d`

**Prompt**

> Make the opening of a widescreen documentary. Fly over the map to the valley, show the place as a photo card, introduce the engineer with a portrait card, then show the contract with the important line highlighted. Calm, slow camera, one gold accent.

### Explainer: question, analogy, system, answer

<img src="gallery/combo_explainer.webp" width="560" alt="Explainer: question, analogy, system, answer">

Quiz → this-is-like-that → a miniature world → the chain. For school and science channels.

Scenes: `guess_first` → `same_thing` → `iso_miniature` → `flow_diagram`

**Prompt**

> Explain where tap water comes from. Start with a quiz question, show the idea with a simple comparison, show the whole system as an isometric miniature, and close with a three-card chain.

### History: headline, timeline, chart, vote

<img src="gallery/combo_history.webp" width="560" alt="History: headline, timeline, chart, vote">

Kinetic headline → years → growth → the decision.

Scenes: `kinetic_line` → `timeline_3d` → `line_ribbon_3d` → `boardroom_vote`

**Prompt**

> Tell a company history in 25 seconds: a kinetic headline, a 3D timeline with four years, a glowing 3D line that climbs, and a boardroom vote at the end.

## Charts and numbers

### 3D bar chart, orbiting camera

<img src="gallery/bars_3d_orbit.webp" width="560" alt="3D bar chart, orbiting camera">

Scene `bars_3d_orbit` · Good for: comparing 3 to 6 amounts with drama

**Prompt**

> Show the five tallest mountains as 3D bars. Each bar grows when the voice says its name while the camera slowly circles. Make Everest gold.

<details><summary>Scene sheet</summary>

```json
{
  "say": "…your line…",
  "template": "bars_3d_orbit",
  "params": {
    "title": "The tallest mountains",
    "kicker": "HEIGHT IN METRES",
    "bars": [
      {
        "label": "Everest",
        "value": 8849,
        "display": "8,849 m",
        "color": "#d4af37",
        "land": 1.4
      },
      {
        "label": "K2",
        "value": 8611,
        "display": "8,611 m",
        "land": 2.4
      },
      {
        "label": "Kilimanjaro",
        "value": 5895,
        "display": "5,895 m",
        "land": 3.6
      },
      {
        "label": "Mont Blanc",
        "value": 4806,
        "display": "4,806 m",
        "land": 4.8
      }
    ]
  }
}
```

</details>

### 3D donut chart

<img src="gallery/donut_3d.webp" width="560" alt="3D donut chart">

Scene `donut_3d` · Good for: shares of a whole

**Prompt**

> A 3D donut of how a day is spent. Each slice slides out when it is named, and the centre says 24 hours.

<details><summary>Scene sheet</summary>

```json
{
  "say": "…your line…",
  "template": "donut_3d",
  "params": {
    "title": "Where a day goes",
    "kicker": "24 HOURS",
    "slices": [
      {
        "label": "Sleep",
        "pct": 33,
        "color": "#5b84b1",
        "land": 1.4
      },
      {
        "label": "Work",
        "pct": 33,
        "color": "#d4af37",
        "land": 2.8
      },
      {
        "label": "Phone",
        "pct": 16,
        "color": "#c0392b",
        "land": 4.2
      },
      {
        "label": "The rest",
        "pct": 18,
        "color": "#2e8b57",
        "land": 5.4
      }
    ],
    "center": {
      "big": "24 h",
      "small": "one day"
    }
  }
}
```

</details>

### 3D line chart (ribbon)

<img src="gallery/line_ribbon_3d.webp" width="560" alt="3D line chart (ribbon)">

Scene `line_ribbon_3d` · Good for: a trend over time

**Prompt**

> A glowing 3D ribbon of world population from 1900 to 2025. Each point appears when its year is said.

<details><summary>Scene sheet</summary>

```json
{
  "say": "…your line…",
  "template": "line_ribbon_3d",
  "params": {
    "title": "People on Earth",
    "kicker": "BILLIONS",
    "points": [
      {
        "x": 1900,
        "y": 1.6,
        "label": "1900",
        "display": "1.6",
        "at": 0.8
      },
      {
        "x": 1950,
        "y": 2.5,
        "label": "1950",
        "display": "2.5",
        "at": 2
      },
      {
        "x": 1987,
        "y": 5,
        "label": "1987",
        "display": "5.0",
        "at": 3.4
      },
      {
        "x": 2025,
        "y": 8.2,
        "label": "2025",
        "display": "8.2",
        "at": 5
      }
    ]
  }
}
```

</details>

### Bar chart race

<img src="gallery/bar_race.webp" width="560" alt="Bar chart race">

Scene `bar_race` · Good for: rankings that change

**Prompt**

> A bar chart race of three phone brands from 2010 to 2020. The bars overtake each other.

<details><summary>Scene sheet</summary>

```json
{
  "say": "…your line…",
  "template": "bar_race",
  "params": {
    "title": "Who sells the most phones?",
    "kicker": "MILLIONS A YEAR · SAMPLE DATA",
    "steps": [
      {
        "at": 0.5,
        "values": {
          "Brand A": 90,
          "Brand B": 30,
          "Brand C": 12
        }
      },
      {
        "at": 2.4,
        "values": {
          "Brand A": 80,
          "Brand B": 95,
          "Brand C": 60
        }
      },
      {
        "at": 4.4,
        "values": {
          "Brand A": 40,
          "Brand B": 120,
          "Brand C": 150
        }
      }
    ],
    "colors": {
      "Brand A": "#5b84b1",
      "Brand B": "#d4af37",
      "Brand C": "#2e8b57"
    }
  }
}
```

</details>

### Coin columns (A versus B)

<img src="gallery/versus_split.webp" width="560" alt="Coin columns (A versus B)">

Scene `versus_split` · Good for: two amounts side by side

**Prompt**

> Split the screen: a cup of coffee every day against one a week, over a year. Each side builds up coin by coin.

<details><summary>Scene sheet</summary>

```json
{
  "say": "…your line…",
  "template": "versus_split",
  "params": {
    "title": "One year of coffee",
    "left": {
      "name": "Every day",
      "value": 1095,
      "display": "$1,095",
      "color": "#c0392b",
      "land": 2.6
    },
    "right": {
      "name": "Once a week",
      "value": 156,
      "display": "$156",
      "color": "#2e8b57",
      "land": 4
    }
  }
}
```

</details>

### Stacks of banknotes

<img src="gallery/money_3d.webp" width="560" alt="Stacks of banknotes">

Scene `money_3d` · Good for: making one sum feel big

**Prompt**

> Stack real-looking banknotes until they reach one million dollars. The number counts up with the pile.

<details><summary>Scene sheet</summary>

```json
{
  "say": "…your line…",
  "template": "money_3d",
  "params": {
    "value": 1000000,
    "prefix": "$",
    "label": "in small notes",
    "kicker": "ONE MILLION",
    "land": 4
  }
}
```

</details>

### 3D waterfall chart

<img src="gallery/waterfall_3d.webp" width="560" alt="3D waterfall chart">

Scene `waterfall_3d` · Good for: what is left after each step

**Prompt**

> A 3D waterfall: a $3,000 salary, then rent, food and bills falling away, then what is left.

<details><summary>Scene sheet</summary>

```json
{
  "say": "…your line…",
  "template": "waterfall_3d",
  "params": {
    "title": "Where the salary goes",
    "kicker": "ONE MONTH",
    "prefix": "$",
    "suffix": "",
    "steps": [
      {
        "label": "Salary",
        "value": 3000,
        "display": "$3,000",
        "land": 1.6
      },
      {
        "label": "Rent",
        "delta": -1200,
        "display": "−$1,200",
        "land": 3
      },
      {
        "label": "Food",
        "delta": -700,
        "display": "−$700",
        "land": 4.4
      },
      {
        "label": "Left",
        "value": 1100,
        "display": "$1,100",
        "land": 6
      }
    ]
  }
}
```

</details>

### One big number

<img src="gallery/figure_card.webp" width="560" alt="One big number">

Scene `figure_card` · Good for: a single fact that must stick

**Prompt**

> One huge number in the middle: light travels 299,792 kilometres in a second. Count up and stop on the word.

<details><summary>Scene sheet</summary>

```json
{
  "say": "…your line…",
  "template": "figure_card",
  "params": {
    "value": 299792,
    "suffix": " km",
    "label": "light travels in one second",
    "kicker": "SPEED OF LIGHT",
    "land": 2.6,
    "compare": {
      "text": "more than 7 times around the Earth"
    }
  }
}
```

</details>

### Card chain (cause and effect)

<img src="gallery/flow_diagram.webp" width="560" alt="Card chain (cause and effect)">

Scene `flow_diagram` · Good for: steps, causes, money flows

**Prompt**

> Three cards with arrows: rain, river, tap. Little drops travel along the arrows.

<details><summary>Scene sheet</summary>

```json
{
  "say": "…your line…",
  "template": "flow_diagram",
  "params": {
    "kicker": "FROM CLOUD TO KITCHEN",
    "mode": "chain",
    "nodes": [
      {
        "label": "Rain",
        "sub": "falls on the hills",
        "at": 0.5
      },
      {
        "label": "River",
        "sub": "carries it down",
        "at": 2
      },
      {
        "label": "Tap",
        "sub": "cleaned on the way",
        "at": 3.5
      }
    ]
  }
}
```

</details>

### Result against expectation

<img src="gallery/bar_vs_line.webp" width="560" alt="Result against expectation">

Scene `bar_vs_line` · Good for: promise and reality

**Prompt**

> A bar for what we promised and a dashed line for what people expected. Label the gap.

<details><summary>Scene sheet</summary>

```json
{
  "say": "…your line…",
  "template": "bar_vs_line",
  "params": {
    "head": "Steps walked today",
    "bars": [
      {
        "label": "Monday",
        "value": 5200,
        "expect": 10000,
        "at": 0.6,
        "expect_at": 1.8,
        "gap": {
          "label": "4,800 short",
          "at": 3
        }
      }
    ],
    "max": 11500
  }
}
```

</details>

### Growth tree

<img src="gallery/growth_tree.webp" width="560" alt="Growth tree">

Scene `growth_tree` · Good for: savings, habits, anything that compounds

**Prompt**

> Plant one coin and let it grow into a tree over 30 years at 8 percent. Stop at year 10, 20 and 30.

<details><summary>Scene sheet</summary>

```json
{
  "say": "…your line…",
  "template": "growth_tree",
  "params": {
    "head": "Plant $1,000 once",
    "principal": 1000,
    "rate": 0.08,
    "years": [
      [
        0.5,
        0
      ],
      [
        2.4,
        10
      ],
      [
        4.6,
        20
      ],
      [
        7,
        30
      ]
    ],
    "stops": [
      {
        "year": 10,
        "at": 2.4
      },
      {
        "year": 20,
        "at": 4.6
      },
      {
        "year": 30,
        "at": 7
      }
    ],
    "max_year": 30
  }
}
```

</details>

### Fall and climb

<img src="gallery/fall_and_climb.webp" width="560" alt="Fall and climb">

Scene `fall_and_climb` · Good for: why losses hurt more than gains help

**Prompt**

> Show that after a 50 percent fall you need a 100 percent climb. A figure falls down one side and climbs the other.

<details><summary>Scene sheet</summary>

```json
{
  "say": "…your line…",
  "template": "fall_and_climb",
  "params": {
    "head": "The deeper the fall",
    "rows": [
      {
        "fall": 10,
        "need": 11,
        "at": 0.5,
        "need_at": 1.2
      },
      {
        "fall": 25,
        "need": 33,
        "at": 2.2,
        "need_at": 3
      },
      {
        "fall": 50,
        "need": 100,
        "at": 4,
        "need_at": 5
      }
    ]
  }
}
```

</details>

### Price tag

<img src="gallery/price_tag.webp" width="560" alt="Price tag">

Scene `price_tag` · Good for: discounts and price changes

**Prompt**

> A price tag that goes from $100 to $50 to $75 with a badge for every step, and a note for the missing part.

<details><summary>Scene sheet</summary>

```json
{
  "say": "…your line…",
  "template": "price_tag",
  "params": {
    "head": "Half off, then half back",
    "steps": [
      {
        "price": 100,
        "at": 0
      },
      {
        "price": 50,
        "badge": "−50%",
        "at": 1.6
      },
      {
        "price": 75,
        "badge": "+50%",
        "at": 3.2
      }
    ],
    "gap": {
      "label": "$25 short",
      "at": 4.4
    }
  }
}
```

</details>

### Calculator being filled in

<img src="gallery/calc_panel.webp" width="560" alt="Calculator being filled in">

Scene `calc_panel` · Good for: showing a tool or a sum

**Prompt**

> A calculator panel that types in the amount, the interest and the years, then lands on the result.

<details><summary>Scene sheet</summary>

```json
{
  "say": "…your line…",
  "template": "calc_panel",
  "params": {
    "head": "Try your own number",
    "url": "example.com/calculator",
    "fields": [
      {
        "label": "Amount",
        "value": "$1,000",
        "at": 0.6
      },
      {
        "label": "Interest",
        "value": "8%",
        "at": 1.6
      },
      {
        "label": "Years",
        "value": "30",
        "at": 2.6
      }
    ],
    "result": {
      "label": "You end with",
      "value": 10063,
      "land": 4.4
    }
  }
}
```

</details>

### Shelf of jars (average)

<img src="gallery/jar_index.webp" width="560" alt="Shelf of jars (average)">

Scene `jar_index` · Good for: averages, indexes, weighted numbers

**Prompt**

> Fifty jars on a shelf, five big and forty-five small, and one number for the whole shelf. The big ones empty and the number drops.

<details><summary>Scene sheet</summary>

```json
{
  "say": "…your line…",
  "template": "jar_index",
  "params": {
    "title": "One number for the shelf",
    "big": 5,
    "small": 45,
    "big_weight": 0.4,
    "base": 1000,
    "word": "the shelf",
    "number_at": 0.8,
    "moves": [
      {
        "who": "small",
        "count": 30,
        "pct": 4,
        "at": 2
      },
      {
        "who": "big",
        "count": 3,
        "pct": -12,
        "at": 3.8
      }
    ]
  }
}
```

</details>

### Crowd of people

<img src="gallery/crowd_grid.webp" width="560" alt="Crowd of people">

Scene `crowd_grid` · Good for: "9 out of 10", surveys, odds

**Prompt**

> A crowd of 100 little people. Nine out of ten turn red when the voice says nine.

<details><summary>Scene sheet</summary>

```json
{
  "say": "…your line…",
  "template": "crowd_grid",
  "params": {
    "cols": 20,
    "rows": 5,
    "scatter": true,
    "groups": [
      {
        "count": 90,
        "color": "loss",
        "label": "90 give up",
        "at": 1,
        "len": 1.4
      },
      {
        "count": 10,
        "color": "gain",
        "label": "10 keep going",
        "at": 3,
        "len": 0.8
      }
    ]
  }
}
```

</details>

## Story and people

### Character scene with speech bubbles

<img src="gallery/story_stage.webp" width="560" alt="Character scene with speech bubbles">

Scene `story_stage` · Good for: turning an idea into a small story

**Prompt**

> Grandma stands behind the counter of her shop and a boy asks why the price went up. They answer each other with speech bubbles and gestures.

<details><summary>Scene sheet</summary>

```json
{
  "say": "…your line…",
  "template": "story_stage",
  "params": {
    "place": "shop",
    "counter": true,
    "cast": [
      {
        "who": "grandma",
        "x": 0.7
      },
      {
        "who": "boy",
        "x": 0.28
      }
    ],
    "moods": [
      {
        "who": "boy",
        "mood": "think",
        "at": 0
      },
      {
        "who": "grandma",
        "mood": "happy",
        "at": 3
      },
      {
        "who": "boy",
        "mood": "shock",
        "at": 4.4
      }
    ],
    "acts": [
      {
        "who": "boy",
        "pose": "shrug",
        "at": 0.6
      },
      {
        "who": "grandma",
        "pose": "show_left",
        "at": 3,
        "item": "mango"
      }
    ],
    "says": [
      {
        "who": "boy",
        "text": "Why so much today?",
        "at": 0.7,
        "out": 2.8
      },
      {
        "who": "grandma",
        "text": "It rained all week!",
        "at": 3.1
      }
    ]
  }
}
```

</details>

### Stick figures acting

<img src="gallery/stickman_scene.webp" width="560" alt="Stick figures acting">

Scene `stickman_scene` · Good for: scenes with several people, history, work

**Prompt**

> Two stick figures in front of a hill: the inspector walks in and points, the worker hands over a file.

<details><summary>Scene sheet</summary>

```json
{
  "say": "…your line…",
  "template": "stickman_scene",
  "params": {
    "setting": {
      "preset": "mine",
      "life": [
        {
          "type": "trucks",
          "layer": "mid",
          "count": 3,
          "speed": 70,
          "scale": 0.95
        },
        {
          "type": "clouds",
          "layer": "far",
          "count": 4
        },
        {
          "type": "birds",
          "layer": "far",
          "count": 3,
          "y": 170
        }
      ]
    },
    "camera": {
      "x": [
        0,
        120
      ],
      "zoom": [
        1.0,
        1.05
      ]
    },
    "actors": [
      {
        "id": "a",
        "preset": "company_secretary",
        "x": 60,
        "dir": 1,
        "scale": 3.0,
        "track": [
          {
            "at": 0.2,
            "walk": 460
          },
          {
            "at": 3,
            "pose": "point",
            "len": 1.6
          }
        ]
      },
      {
        "id": "b",
        "preset": "truck_driver",
        "x": 420,
        "dir": 1,
        "scale": 3.0,
        "hold": "file",
        "track": [
          {
            "at": 0.2,
            "walk": 640
          },
          {
            "at": 2.6,
            "face": -1
          },
          {
            "at": 4.8,
            "handover": "file",
            "to": "a",
            "len": 1.6
          }
        ]
      }
    ]
  }
}
```

</details>

### Face that feels every moment

<img src="gallery/trader_face.webp" width="560" alt="Face that feels every moment">

Scene `trader_face` · Good for: emotions along a line

**Prompt**

> A face reacts while the line behind it climbs and crashes: calm, greedy, smug, shocked, sad.

<details><summary>Scene sheet</summary>

```json
{
  "say": "…your line…",
  "template": "trader_face",
  "params": {
    "path": [
      [
        0,
        100
      ],
      [
        2.4,
        130
      ],
      [
        3,
        132
      ],
      [
        3.6,
        108
      ],
      [
        5,
        90
      ],
      [
        6.8,
        84
      ]
    ],
    "moods": [
      {
        "mood": "calm",
        "at": 0
      },
      {
        "mood": "greedy",
        "at": 1.2
      },
      {
        "mood": "smug",
        "at": 2.6
      },
      {
        "mood": "shock",
        "at": 3.4
      },
      {
        "mood": "sad",
        "at": 5.2
      }
    ],
    "tags": [
      {
        "label": "finally!",
        "at": 2.5,
        "out": 3.3,
        "color": "gain"
      }
    ]
  }
}
```

</details>

### Person card

<img src="gallery/person_reveal.webp" width="560" alt="Person card">

Scene `person_reveal` · Good for: introducing somebody

**Prompt**

> Introduce the inventor with a portrait card: name, role, and the years typed underneath.

<details><summary>Scene sheet</summary>

```json
{
  "say": "…your line…",
  "template": "person_reveal",
  "params": {
    "name": "Ada Miller",
    "role": "Engineer and inventor",
    "years": "FICTIONAL EXAMPLE",
    "preset": "board_director_4",
    "tree": {
      "children": [
        "Workshop",
        "Factory"
      ]
    }
  }
}
```

</details>

### Family tree

<img src="gallery/family_tree_anim.webp" width="560" alt="Family tree">

Scene `family_tree_anim` · Good for: families, teams, who is related to whom

**Prompt**

> Grow a family tree generation by generation: a father, then his two children, one after the other. Highlight the younger one.

<details><summary>Scene sheet</summary>

```json
{
  "say": "…your line…",
  "template": "family_tree_anim",
  "params": {
    "kicker": "THE MILLER FAMILY",
    "focus": [
      "c"
    ],
    "at": {
      "0": 0.3,
      "1": 1.6
    },
    "members": [
      {
        "id": "a",
        "name": "Arthur",
        "sub": "founder",
        "gen": 0,
        "x": 0,
        "preset": "board_director_5"
      },
      {
        "id": "b1",
        "name": "Clara",
        "gen": 1,
        "x": -1.5,
        "at": 1.6,
        "parent": "a",
        "preset": "board_director_4"
      },
      {
        "id": "c",
        "name": "Leo",
        "gen": 1,
        "x": 1.5,
        "at": 3.2,
        "parent": "a",
        "preset": "professional"
      }
    ]
  }
}
```

</details>

### Vote around a table

<img src="gallery/boardroom_vote.webp" width="560" alt="Vote around a table">

Scene `boardroom_vote` · Good for: decisions, elections, juries

**Prompt**

> Seven people around a round table vote one after another. Count yes and no.

<details><summary>Scene sheet</summary>

```json
{
  "say": "…your line…",
  "template": "boardroom_vote",
  "params": {
    "title": "The vote",
    "kicker": "SEVEN SEATS",
    "seats": [
      {
        "name": "Seat 1",
        "vote": "yes"
      },
      {
        "name": "Seat 2",
        "vote": "yes"
      },
      {
        "name": "Seat 3",
        "vote": "no"
      },
      {
        "name": "Seat 4",
        "vote": "yes"
      },
      {
        "name": "Seat 5",
        "vote": "no"
      },
      {
        "name": "Seat 6",
        "vote": "yes"
      },
      {
        "name": "Seat 7",
        "vote": "no"
      }
    ],
    "tally": true
  }
}
```

</details>

### Pixel-art explainer

<img src="gallery/pixel_explainer.webp" width="560" alt="Pixel-art explainer">

Scene `pixel_explainer` · Good for: playful how-it-works

**Prompt**

> Pixel art: a seed, a tree, an apple. Tokens travel from one to the next.

<details><summary>Scene sheet</summary>

```json
{
  "say": "…your line…",
  "template": "pixel_explainer",
  "params": {
    "sprites": [
      {
        "src": "media/seed.png",
        "label": "Seed",
        "at": 0.4
      },
      {
        "src": "media/tree.png",
        "label": "Tree",
        "at": 1.8
      },
      {
        "src": "media/apple.png",
        "label": "Apple",
        "at": 3.2
      }
    ],
    "chips": [
      {
        "text": "five years in between",
        "at": 4.2
      }
    ]
  }
}
```

</details>

## Places and documents

### Flying map

<img src="gallery/map_fly.webp" width="560" alt="Flying map">

Scene `map_fly` · Good for: journeys, trade routes, where it happened

**Prompt**

> Fly over the world map from London to Dubai to Singapore. Drop a pin when each city is said.

<details><summary>Scene sheet</summary>

```json
{
  "say": "…your line…",
  "template": "map_fly",
  "params": {
    "map": "world",
    "stops": [
      {
        "name": "LONDON",
        "lon": -0.13,
        "lat": 51.5,
        "at": 0.6
      },
      {
        "name": "DUBAI",
        "lon": 55.3,
        "lat": 25.2,
        "at": 2.8
      },
      {
        "name": "SINGAPORE",
        "lon": 103.8,
        "lat": 1.35,
        "at": 5
      }
    ]
  }
}
```

</details>

### Isometric miniature city

<img src="gallery/iso_miniature.webp" width="560" alt="Isometric miniature city">

Scene `iso_miniature` · Good for: a whole system at one glance

**Prompt**

> A tiny isometric port: a bank, a factory, a jetty with a crane, a ship leaving and trucks driving in.

<details><summary>Scene sheet</summary>

```json
{
  "say": "…your line…",
  "template": "iso_miniature",
  "params": {
    "palette": "earth",
    "ground": [
      {
        "from": [
          -2,
          -2
        ],
        "to": [
          18,
          12
        ]
      },
      {
        "from": [
          12,
          -2
        ],
        "to": [
          20,
          8
        ],
        "water": true
      }
    ],
    "paths": {
      "sea": [
        [
          14,
          7
        ],
        [
          14,
          -2
        ]
      ],
      "way": [
        [
          0,
          3.6
        ],
        [
          10,
          3.6
        ]
      ]
    },
    "pieces": [
      {
        "type": "road",
        "path": "way"
      },
      {
        "type": "bank",
        "at": [
          0,
          0.6
        ],
        "sign": "BANK"
      },
      {
        "type": "factory",
        "at": [
          4,
          0.8
        ],
        "sign": "FACTORY"
      },
      {
        "type": "house",
        "at": [
          1,
          5.4
        ]
      },
      {
        "type": "house",
        "at": [
          3,
          5.8
        ]
      },
      {
        "type": "tree",
        "at": [
          5,
          5.6
        ]
      },
      {
        "type": "tree",
        "at": [
          6,
          6.2
        ]
      },
      {
        "type": "jetty",
        "at": [
          9.4,
          3.2
        ],
        "size": [
          2.8,
          0.9
        ]
      },
      {
        "type": "crane",
        "at": [
          10.6,
          2.4
        ]
      }
    ],
    "movers": [
      {
        "type": "ship",
        "path": "sea",
        "speed": 0.7,
        "count": 1
      },
      {
        "type": "truck",
        "path": "way",
        "speed": 1.2,
        "count": 2
      }
    ],
    "camera": [
      {
        "t": 0,
        "at": [
          6,
          3.4
        ],
        "zoom": 1.0
      },
      {
        "t": 6,
        "at": [
          8,
          3.2
        ],
        "zoom": 1.15
      }
    ]
  }
}
```

</details>

### Place card

<img src="gallery/place_card.webp" width="560" alt="Place card">

Scene `place_card` · Good for: showing a real place from a photo

**Prompt**

> Show a photo of the valley as a framed card with its name and a rubber stamp that lands on the date.

<details><summary>Scene sheet</summary>

```json
{
  "say": "…your line…",
  "template": "place_card",
  "params": {
    "image": "media/valley.jpg",
    "credit": "Picture: Sameep's Studio",
    "name": "The Silent Valley",
    "sub": "Drawn for this gallery",
    "title": "It began here",
    "stamp": "SPRING 1911",
    "stamp_at": 2.4
  }
}
```

</details>

### Torch in a dark room

<img src="gallery/light_reveal.webp" width="560" alt="Torch in a dark room">

Scene `light_reveal` · Good for: secrets and discoveries

**Prompt**

> The picture is dark. A torch beam sweeps in from the left and stops on the hut, dust floats in the light.

<details><summary>Scene sheet</summary>

```json
{
  "say": "…your line…",
  "template": "light_reveal",
  "params": {
    "image": "media/valley.jpg",
    "from": [
      300,
      300
    ],
    "focus": [
      1180,
      640
    ],
    "settle": 2.6,
    "radius": 300
  }
}
```

</details>

### 3D document

<img src="gallery/document_3d.webp" width="560" alt="3D document">

Scene `document_3d` · Good for: contracts, letters, court papers

**Prompt**

> A contract turns towards the camera, the important line gets highlighted and a red VOID stamp slams on it.

<details><summary>Scene sheet</summary>

```json
{
  "say": "…your line…",
  "template": "document_3d",
  "params": {
    "title": "AGREEMENT",
    "title2": "between two partners",
    "date": "4 March 1998",
    "key": "Either side may leave with 30 days notice",
    "signature": "A. Miller",
    "stamp": "VOID",
    "stampColor": "#c0392b",
    "at": {
      "turn": 0.4,
      "highlight": 2.2,
      "stamp": 4
    }
  }
}
```

</details>

### 3D timeline

<img src="gallery/timeline_3d.webp" width="560" alt="3D timeline">

Scene `timeline_3d` · Good for: history in four to six steps

**Prompt**

> Walk along a 3D timeline of flight: 1903, 1927, 1969 and today.

<details><summary>Scene sheet</summary>

```json
{
  "say": "…your line…",
  "template": "timeline_3d",
  "params": {
    "title": "From sand to stars",
    "kicker": "A SHORT HISTORY OF FLIGHT",
    "events": [
      {
        "year": "1903",
        "label": "First powered flight",
        "at": 0.6
      },
      {
        "year": "1927",
        "label": "Alone over the Atlantic",
        "at": 2.4
      },
      {
        "year": "1969",
        "label": "People on the Moon",
        "at": 4.4
      },
      {
        "year": "2021",
        "label": "A helicopter on Mars",
        "at": 6.2
      }
    ]
  }
}
```

</details>

### Web of connections

<img src="gallery/ownership_web_3d.webp" width="560" alt="Web of connections">

Scene `ownership_web_3d` · Good for: who owns or controls what

**Prompt**

> A 3D web: one parent company at the top, three companies below, and glowing lines with percentages.

<details><summary>Scene sheet</summary>

```json
{
  "say": "…your line…",
  "template": "ownership_web_3d",
  "params": {
    "title": "Who controls whom",
    "kicker": "EXAMPLE GROUP",
    "nodes": [
      {
        "id": "a",
        "label": "Parent Co",
        "level": 1,
        "x": 0,
        "color": "#d4af37"
      },
      {
        "id": "b",
        "label": "Shops",
        "level": 0,
        "x": -1
      },
      {
        "id": "c",
        "label": "Farms",
        "level": 0,
        "x": 0
      },
      {
        "id": "d",
        "label": "Trucks",
        "level": 0,
        "x": 1
      }
    ],
    "edges": [
      {
        "from": "a",
        "to": "b",
        "label": "51%",
        "at": 1.2
      },
      {
        "from": "a",
        "to": "c",
        "label": "80%",
        "at": 2.6
      },
      {
        "from": "a",
        "to": "d",
        "label": "100%",
        "at": 4
      }
    ]
  }
}
```

</details>

### Your own video clip

<img src="gallery/clip.webp" width="560" alt="Your own video clip">

Scene `clip` · Good for: real footage between the drawings

**Prompt**

> Play my clip valley.mp4 from second 1 and put the title "Before sunrise" at the bottom.

<details><summary>Scene sheet</summary>

```json
{
  "say": "…your line…",
  "template": "clip",
  "params": {
    "src": "media/valley.mp4",
    "in": 0.5
  }
}
```

</details>

## Explaining ideas

### This is like that (analogy)

<img src="gallery/same_thing.webp" width="560" alt="This is like that (analogy)">

Scene `same_thing` · Good for: explaining something new with something known

**Prompt**

> Explain a computer with a kitchen: two columns, and each pair slides in when it is said.

<details><summary>Scene sheet</summary>

```json
{
  "say": "…your line…",
  "template": "same_thing",
  "params": {
    "head": "A computer is a kitchen",
    "left_title": "Kitchen",
    "right_title": "Computer",
    "pairs": [
      {
        "thing": "box",
        "left": "Fridge",
        "right": "Hard disk",
        "at": 0.6
      },
      {
        "thing": "doc",
        "left": "Recipe",
        "right": "Program",
        "at": 2.2
      },
      {
        "thing": "shop",
        "left": "Cook",
        "right": "Processor",
        "at": 3.8
      }
    ],
    "stops": {
      "label": "but a computer never gets hungry",
      "at": 5.4
    }
  }
}
```

</details>

### Quiz with a countdown

<img src="gallery/guess_first.webp" width="560" alt="Quiz with a countdown">

Scene `guess_first` · Good for: making people take part

**Prompt**

> Ask a question with three answers, let a ring count down, then reveal the right one and say why.

<details><summary>Scene sheet</summary>

```json
{
  "say": "…your line…",
  "template": "guess_first",
  "params": {
    "question": "Which planet has the longest day?",
    "options": [
      "Earth",
      "Venus",
      "Jupiter"
    ],
    "answer": 1,
    "ask_at": [
      0.8,
      1.2,
      1.6
    ],
    "ring": [
      2.2,
      4.2
    ],
    "reveal_at": 4.3,
    "why": "one turn takes 243 Earth days"
  }
}
```

</details>

### Seesaw with real weights

<img src="gallery/seesaw.webp" width="560" alt="Seesaw with real weights">

Scene `seesaw` · Good for: balance, power, many small against one big

**Prompt**

> Forty small balls land on the left side of a seesaw, then one big ball lands on the right and tips it.

<details><summary>Scene sheet</summary>

```json
{
  "say": "…your line…",
  "template": "seesaw",
  "params": {
    "head": "Who tips the balance?",
    "drops": [
      {
        "side": "left",
        "count": 40,
        "size": 0.8,
        "weight": 1,
        "color": "cool",
        "at": 0.8,
        "label": "40 small votes"
      },
      {
        "side": "right",
        "count": 1,
        "size": 3.6,
        "weight": 160,
        "color": "key",
        "at": 3.4,
        "label": "1 heavy vote",
        "label_y": 7
      }
    ]
  }
}
```

</details>

### Coins falling into jars

<img src="gallery/coin_jars.webp" width="560" alt="Coins falling into jars">

Scene `coin_jars` · Good for: amounts you can count

**Prompt**

> Three glass jars, coins fall in with real physics: 2, then 7, then 20.

<details><summary>Scene sheet</summary>

```json
{
  "say": "…your line…",
  "template": "coin_jars",
  "params": {
    "head": "Same effort, three years",
    "coin": "1 coin = 10 hours",
    "jars": [
      {
        "label": "year 1",
        "count": 2,
        "value": "20 h",
        "at": 0.6,
        "land": 1.4
      },
      {
        "label": "year 2",
        "count": 7,
        "value": "70 h",
        "at": 2.4,
        "land": 3.4
      },
      {
        "label": "year 3",
        "count": 20,
        "value": "200 h",
        "at": 4.4,
        "land": 6.2
      }
    ]
  }
}
```

</details>

### One shape becomes another

<img src="gallery/shape_morph.webp" width="560" alt="One shape becomes another">

Scene `shape_morph` · Good for: a surprising link between two things

**Prompt**

> A mango slowly turns into a bar on a chart when the voice says chart.

<details><summary>Scene sheet</summary>

```json
{
  "say": "…your line…",
  "template": "shape_morph",
  "params": {
    "steps": [
      {
        "form": "mango",
        "label": "a price at the market",
        "color": "key",
        "at": 0.3
      },
      {
        "form": "candle",
        "label": "a price on a chart",
        "color": "gain",
        "at": 2.4
      }
    ]
  }
}
```

</details>

### Gate that says yes or no

<img src="gallery/metro_gate.webp" width="560" alt="Gate that says yes or no">

Scene `metro_gate` · Good for: rules, what is allowed

**Prompt**

> Bags go through an airport gate: water bottle no, book yes, scissors no.

<details><summary>Scene sheet</summary>

```json
{
  "say": "…your line…",
  "template": "metro_gate",
  "params": {
    "head": "What may come on board?",
    "cards": [
      {
        "label": "A book",
        "ok": true,
        "at": 0.8
      },
      {
        "label": "Scissors",
        "ok": false,
        "at": 2.8
      },
      {
        "label": "A sandwich",
        "ok": true,
        "at": 4.8
      }
    ]
  }
}
```

</details>

### Slow replay with marks

<img src="gallery/replay.webp" width="560" alt="Slow replay with marks">

Scene `replay` · Good for: repeating the key moment

**Prompt**

> Play the price tag moment again in slow motion, circle the drop, and end on one line to remember.

<details><summary>Scene sheet</summary>

```json
{
  "say": "…your line…",
  "template": "replay",
  "params": {
    "of": "the first words of an earlier line",
    "name": "The half trick",
    "meaning": "half of a smaller number is smaller",
    "meaning_at": 1.2,
    "from": 0.05,
    "tape": [
      [
        0.8,
        0.05
      ],
      [
        3,
        0.4
      ],
      [
        4.6,
        0.4
      ],
      [
        6,
        0.95
      ]
    ],
    "marks": [
      {
        "x": 0.42,
        "y": 0.66,
        "r": 0.08,
        "label": "half of $100",
        "at": 3.2,
        "out": 4.6,
        "side": "left",
        "color": "key"
      }
    ],
    "line": {
      "text": "Percent of what?"
    }
  }
}
```

</details>

### One thing cut into 100 pieces

<img src="gallery/shop_shares.webp" width="560" alt="One thing cut into 100 pieces">

Scene `shop_shares` · Good for: shares, ownership, parts

**Prompt**

> One shop is cut into 100 pieces, one piece lifts out, and four buyers take theirs.

<details><summary>Scene sheet</summary>

```json
{
  "say": "…your line…",
  "template": "shop_shares",
  "params": {
    "head": "One shop, 100 pieces",
    "need": {
      "label": "needs money to grow",
      "at": 0.4
    },
    "split_at": 1.8,
    "one": {
      "at": 3,
      "label": "1 piece = 1 share"
    },
    "sell": {
      "at": 4.6,
      "buyers": 4,
      "label": "100 owners"
    }
  }
}
```

</details>

### Auction in the street

<img src="gallery/street_auction.webp" width="560" alt="Auction in the street">

Scene `street_auction` · Good for: how a price is made

**Prompt**

> People call out higher prices for one ticket. When nobody calls, the price falls.

<details><summary>Scene sheet</summary>

```json
{
  "say": "…your line…",
  "template": "street_auction",
  "params": {
    "head": "Who sets the price?",
    "item": "ticket",
    "start": 100,
    "calls": [
      {
        "who": 1,
        "price": 110,
        "at": 1.2
      },
      {
        "who": 3,
        "price": 125,
        "at": 2.6
      }
    ],
    "quiet": {
      "at": 4.4,
      "price": 90,
      "label": "nobody calls? it falls"
    }
  }
}
```

</details>

## Words on screen

### Kinetic headline

<img src="gallery/kinetic_line.webp" width="560" alt="Kinetic headline">

Scene `kinetic_line` · Good for: a strong sentence or a chapter opening

**Prompt**

> Big words fly in one after another: "Nobody saw it coming". Make NOBODY gold.

<details><summary>Scene sheet</summary>

```json
{
  "say": "…your line…",
  "template": "kinetic_line",
  "params": {
    "headline": "Nobody saw it coming",
    "gold": [
      "NOBODY"
    ],
    "at": [
      0.4,
      1.1,
      1.6,
      2.0
    ],
    "sub": "Chapter one"
  }
}
```

</details>

### Punch lines

<img src="gallery/punch_lines.webp" width="560" alt="Punch lines">

Scene `punch_lines` · Good for: hooks, slogans, lists

**Prompt**

> Three short lines land exactly when they are spoken: Wake up. Show up. Never give up.

<details><summary>Scene sheet</summary>

```json
{
  "say": "…your line…",
  "template": "punch_lines",
  "params": {
    "lines": [
      {
        "text": "Wake up.",
        "at": 0.4,
        "color": "cool"
      },
      {
        "text": "Show up.",
        "at": 1.7,
        "color": "key"
      },
      {
        "text": "Never give up.",
        "at": 3,
        "color": "gain"
      }
    ],
    "keep": true
  }
}
```

</details>

### Channel intro

<img src="gallery/brand_sting.webp" width="560" alt="Channel intro">

Scene `brand_sting` · Good for: the first or last seconds

**Prompt**

> A golden crown builds itself above my channel name and tagline.

<details><summary>Scene sheet</summary>

```json
{
  "say": "…your line…",
  "template": "brand_sting",
  "params": {
    "name": "YOUR CHANNEL",
    "tagline": "STORIES THAT MOVE"
  }
}
```

</details>

### End card

<img src="gallery/end_card.webp" width="560" alt="End card">

Scene `end_card` · Good for: subscribe, website, thank you

**Prompt**

> Finish with my channel name, "Follow for more" and my address typing itself.

<details><summary>Scene sheet</summary>

```json
{
  "say": "…your line…",
  "template": "end_card",
  "params": {
    "name": "Your Channel",
    "line": "Follow for more",
    "url": "example.com",
    "foot": "A new video every week"
  }
}
```

</details>

### Lottie animation

<img src="gallery/lottie_clip.webp" width="560" alt="Lottie animation">

Scene `lottie_clip` · Good for: playing a ready-made Lottie file

**Prompt**

> Play the Lottie file ball.json in the middle with the label "It keeps going".

<details><summary>Scene sheet</summary>

```json
{
  "say": "…your line…",
  "template": "lottie_clip",
  "params": {
    "src": "media/ball.json",
    "at": 0.2,
    "loop": true,
    "label": "It keeps going",
    "label_at": 1
  }
}
```

</details>

## Money and markets

### How a candle is made

<img src="gallery/candle_day.webp" width="560" alt="How a candle is made">

Scene `candle_day` · Good for: teaching candlestick charts

**Prompt**

> Follow the price of tomatoes through one day and build the candle next to it: open, high, low, close.

<details><summary>Scene sheet</summary>

```json
{
  "say": "…your line…",
  "template": "candle_day",
  "params": {
    "head": "One market day, one candle",
    "left_title": "Tomato price through the day",
    "right_title": "The candle",
    "times": [
      "9 AM",
      "6 PM"
    ],
    "stops": [
      {
        "name": "Open",
        "price": 40,
        "at": 0.6
      },
      {
        "name": "High",
        "price": 52,
        "at": 2
      },
      {
        "name": "Low",
        "price": 36,
        "at": 3.6
      },
      {
        "name": "Close",
        "price": 48,
        "at": 5
      }
    ],
    "focus": [
      {
        "what": "body",
        "at": 6,
        "label": "open to close"
      }
    ]
  }
}
```

</details>

### Candle shapes

<img src="gallery/candle_shapes.webp" width="560" alt="Candle shapes">

Scene `candle_shapes` · Good for: a small dictionary of shapes

**Prompt**

> Show four candle shapes with their names and one line of meaning each.

<details><summary>Scene sheet</summary>

```json
{
  "say": "…your line…",
  "template": "candle_shapes",
  "params": {
    "head": "Four shapes to know",
    "shapes": [
      {
        "name": "Marubozu",
        "meaning": "One side won all day.",
        "o": 12,
        "h": 90,
        "l": 12,
        "c": 90,
        "at": 0.4
      },
      {
        "name": "Doji",
        "meaning": "Nobody won.",
        "o": 50,
        "h": 88,
        "l": 12,
        "c": 51,
        "at": 1.8
      },
      {
        "name": "Hammer",
        "meaning": "Sellers pushed. Buyers pushed back.",
        "o": 70,
        "h": 88,
        "l": 10,
        "c": 86,
        "at": 3.2
      },
      {
        "name": "Spinning top",
        "short": "Spinning",
        "meaning": "A small, unsure fight.",
        "o": 44,
        "h": 82,
        "l": 16,
        "c": 56,
        "at": 4.8
      }
    ]
  }
}
```

</details>

### Price chart that prints itself

<img src="gallery/chart_walk.webp" width="560" alt="Price chart that prints itself">

Scene `chart_walk` · Good for: telling the story of a chart

**Prompt**

> Print a chart candle by candle: a long fall, then a bounce at an old low. Mark both.

<details><summary>Scene sheet</summary>

```json
{
  "say": "…your line…",
  "template": "chart_walk",
  "params": {
    "head": "The bounce",
    "path": [
      [
        0,
        100
      ],
      [
        0.25,
        84
      ],
      [
        0.45,
        88
      ],
      [
        0.8,
        58
      ],
      [
        1,
        66
      ]
    ],
    "n": 18,
    "print": [
      [
        0,
        6
      ],
      [
        4,
        18
      ]
    ],
    "levels": [
      {
        "price": 57,
        "label": "buyers waited here before",
        "at": 5,
        "color": "gain",
        "x": 0.36
      }
    ],
    "marks": [
      {
        "i": 9,
        "label": "sellers in control",
        "at": 2.4,
        "out": 4.6,
        "color": "loss"
      }
    ]
  }
}
```

</details>

### Payoff curve

<img src="gallery/payoff_curve.webp" width="560" alt="Payoff curve">

Scene `payoff_curve` · Good for: options and insurance

**Prompt**

> Draw the payoff of a ticket that costs 6 and slide a point from a loss to a profit.

<details><summary>Scene sheet</summary>

```json
{
  "say": "…your line…",
  "template": "payoff_curve",
  "params": {
    "head": "What an option pays",
    "kind": "call",
    "strike": 100,
    "premium": 6,
    "range": [
      80,
      125
    ],
    "draw_at": 0.3,
    "slide": [
      [
        2,
        85
      ],
      [
        3,
        85
      ],
      [
        6,
        120
      ]
    ],
    "tags": [
      {
        "price": 85,
        "label": "you lose only the ticket",
        "at": 2.2,
        "below": true
      }
    ]
  }
}
```

</details>

### Order book as a queue

<img src="gallery/order_queue.webp" width="560" alt="Order book as a queue">

Scene `order_queue` · Good for: buyers and sellers waiting

**Prompt**

> Show buyers and sellers queueing at every price, then one big order eats three levels.

<details><summary>Scene sheet</summary>

```json
{
  "say": "…your line…",
  "template": "order_queue",
  "params": {
    "head": "The queue behind a price",
    "last": 100,
    "buys": [
      {
        "price": 100,
        "qty": 300
      },
      {
        "price": 99,
        "qty": 520
      },
      {
        "price": 98,
        "qty": 800
      },
      {
        "price": 97,
        "qty": 640
      }
    ],
    "sells": [
      {
        "price": 101,
        "qty": 200
      },
      {
        "price": 102,
        "qty": 350
      },
      {
        "price": 103,
        "qty": 600
      },
      {
        "price": 104,
        "qty": 900
      }
    ],
    "sweep": {
      "at": 1.6,
      "label": "one fund buys 1,000",
      "eat": [
        [
          1.6,
          0
        ],
        [
          4.2,
          1000
        ]
      ]
    }
  }
}
```

</details>
