export default {
  "window_minutes": 120,
  "menus": {
    "roast-chicken": {
      "label": "Roast chicken, roasted vegetables, and rice",
      "recipes": [
        {"name": "Roast chicken", "finish": "roast-chicken", "min_hold": 10, "max_hold": 30, "steps": [
          {"id": "prep-chicken", "label": "Prep the chicken", "duration": 10, "after": [], "hands_on": true, "equipment": null, "temperature": null},
          {"id": "roast-chicken", "label": "Roast the chicken", "duration": 35, "after": ["prep-chicken"], "hands_on": false, "equipment": "oven", "temperature": 425}
        ]},
        {"name": "Roasted vegetables", "finish": "roast-vegetables", "min_hold": 0, "max_hold": 5, "steps": [
          {"id": "roast-vegetables", "label": "Roast the vegetables", "duration": 20, "after": [], "hands_on": false, "equipment": "oven", "temperature": 450}
        ]},
        {"name": "Rice", "finish": "cook-rice", "min_hold": 0, "max_hold": 10, "steps": [
          {"id": "cook-rice", "label": "Cook the rice", "duration": 25, "after": [], "hands_on": false, "equipment": "burner", "temperature": null}
        ]}
      ]
    },
    "baked-pasta": {
      "label": "Baked pasta, garlic bread, and green beans",
      "recipes": [
        {"name": "Baked pasta", "finish": "bake-pasta", "min_hold": 5, "max_hold": 25, "steps": [
          {"id": "assemble-pasta", "label": "Assemble the pasta", "duration": 15, "after": [], "hands_on": true, "equipment": null, "temperature": null},
          {"id": "bake-pasta", "label": "Bake the pasta", "duration": 30, "after": ["assemble-pasta"], "hands_on": false, "equipment": "oven", "temperature": 375}
        ]},
        {"name": "Garlic bread", "finish": "bake-bread", "min_hold": 0, "max_hold": 5, "steps": [
          {"id": "prep-bread", "label": "Prep the garlic bread", "duration": 5, "after": [], "hands_on": true, "equipment": null, "temperature": null},
          {"id": "bake-bread", "label": "Bake the garlic bread", "duration": 10, "after": ["prep-bread"], "hands_on": false, "equipment": "oven", "temperature": 425}
        ]},
        {"name": "Green beans", "finish": "cook-beans", "min_hold": 0, "max_hold": 5, "steps": [
          {"id": "cook-beans", "label": "Cook the green beans", "duration": 8, "after": [], "hands_on": true, "equipment": "burner", "temperature": null}
        ]}
      ]
    }
  },
  "kitchens": {
    "one-oven": {"label": "One oven and two burners", "ovens": [{"id": "oven-1", "initial_temperature": 425}], "burners": ["burner-1", "burner-2"]},
    "two-ovens": {"label": "Two ovens and two burners", "ovens": [{"id": "oven-1", "initial_temperature": 425}, {"id": "oven-2", "initial_temperature": 450}], "burners": ["burner-1", "burner-2"]}
  },
  "transitions": [
    {"before": 375, "after": 425, "duration": 10},
    {"before": 425, "after": 375, "duration": 10},
    {"before": 375, "after": 450, "duration": 15},
    {"before": 450, "after": 375, "duration": 15},
    {"before": 425, "after": 450, "duration": 5},
    {"before": 450, "after": 425, "duration": 5}
  ]
}
