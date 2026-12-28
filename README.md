# RockPal

**A calm little 3D shop for the world's calmest pet.**

RockPal sells pet rocks, so the website lets you play with one. Pick up a rock and it looks at you. Drop it and the letters squish. Then six short pages take you from hello to adoption papers.

![RockPal on a desktop screen](docs/desktop.jpg)

## The pages

| Page | What visitors do there |
|---|---|
| Home | Play with the rocks, then choose where to go |
| The rocks | Pick a rock. A card opens with its details, and you can turn it around. |
| Their house | Look around a tiny room at six hours of the day |
| Album | Open old photos one by one |
| Adopt a rock | Three short steps: rock, clothes, name. Then print the adoption papers. |
| Questions | Five answers, what's in the box, and a comparison with other pets |

Every page is short, and "Adopt a rock" is always in the header.

![Their house at night](docs/house.jpg)
![Choosing a flower crown](docs/adopt.jpg)
![RockPal on a phone](docs/phone.jpg)

It works on phones and wide screens, with a keyboard, with animations paused, and in browsers without 3D.

## Before it becomes a real shop

This is a demo by Ian Mendoza. The shop, prices, sizes and policies are samples. To make it real:

1. **Check the photos.** The pictures in `assets/photos` came with the first version of the site. Use them commercially only if you own them or have a license.
2. Confirm every price, size, material, delivery time and the return policy. Check the return policy against local consumer law.
3. Connect the order in `assets/js/adopt.js` to a real checkout or inbox.
4. In `index.html`, remove the demo line in the footer and the `noindex` tag, and put the live address in front of the share image.

---

## For developers

Plain HTML, CSS and JavaScript, plus one library (three.js, included). There is nothing to install or build. Open `index.html`, or upload the folder to Vercel, Netlify or GitHub Pages.

All six pages live in `index.html`, and the address decides which one shows (`#rocks`, `#house` and so on). That way the 3D loads once and pages change instantly. Links can be shared, and the back button works.

| To change | Go to |
|---|---|
| Rock names, details and prices | the `kind` blocks in `index.html`. Every other price is copied from there. |
| Hat and cushion prices | `data-price` in the form in `index.html`, and the price in the question above it |
| Photos and captions | the Album section in `index.html`, and `assets/photos` |
| Colors, fonts and shapes | the top of `assets/css/style.css` |
| Add a page | copy a `<section class="view">`, give it a new `id` and `data-title`, and link to it with `#id` |

```
index.html              all six pages and the cards
assets/css/style.css    all styles
assets/js/pages.js      changing pages, cards, back to top, shared motion
assets/js/stage.js      the small 3D engine: one renderer shared by every scene
assets/js/friends.js    builds a rock: eyes, smile, hats, turning
assets/js/hero.js       home: soft letters and physics
assets/js/rocks.js      the rocks and their detail card
assets/js/house.js      the house and its six hours
assets/js/adopt.js      the three steps and the papers
assets/js/models.js     3D shapes (made by the scripts, no need to edit)
assets/house            the room and its light, loaded only when needed
artwork-source/         the Python scripts that sculpt everything in Blender
```

### Artwork, fonts and library

The 3D artwork was made for this project with the scripts in `artwork-source`. Fonts are Bagel Fat One, Nunito and Gaegu, under the SIL Open Font License. three.js is under the MIT License. The licenses are next to the files.
