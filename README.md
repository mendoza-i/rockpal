# RockPal

**A cute 3D shop for the world's calmest pet.**

RockPal sells pet rocks, so the website lets you play with one. Pick up a rock and it looks at you. Drop it and the letters squish. Then dress it, name it and print its adoption papers.

![RockPal on a desktop screen](docs/desktop.jpg)

## What's on the page

- **A front page that's awake.** Pick up a rock and its name card pops up. Below it are four live cards:
  - what the rocks are doing right now, by the visitor's own clock
  - today's look, a new outfit every day, ready to adopt
  - a pile of old photos that keeps moving
  - a question that turns over to show its answer
- **Meet the family.** Three rocks, each on its own card. Open one to see its details and turn it all the way around.
- **A day at their house.** A tiny room at six hours of the day, with real light.
- **The family album.** Seven old photos. Open one for a closer look.
- **The easiest friend to look after.** A dog, a cat and a houseplant, compared with a rock.
- **What comes in the box.** Five things, five cards.
- **Adopt your rock.** Choose a rock, a hat and a cushion from picture cards, and see them on your rock right away. Then print its papers.
- **Questions.** Six cards that open to show the answer.

A big "Back to top" button follows visitors down the page. On phones it shares a bar with "Adopt a rock".

![The live cards on the front page](docs/front.jpg)
![The three rock cards](docs/cards.jpg)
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

| To change | Go to |
|---|---|
| Rock names, details and prices | the `kind` blocks in `index.html`. Every other rock price is copied from there. |
| Hat and cushion prices | `data-price` in the form in `index.html`, and the price written next to it |
| Photos and captions | the Album section in `index.html`, and `assets/photos` |
| Questions and answers | the Questions section in `index.html`. The front page card reads them from there. |
| What the rocks do at each hour | the hours in the "Their house" section in `index.html`. The front page reads them too. |
| Colors, fonts and shapes | the top of `assets/css/style.css` |

```
index.html              the whole page and its cards
assets/css/style.css    all styles
assets/js/stage.js      the small 3D engine: one renderer shared by every scene
assets/js/motion.js     back to top, menu, arriving words, pause button
assets/js/friends.js    builds a rock: eyes, smile, hats, turning
assets/js/hero.js       the first screen: soft letters and physics
assets/js/front.js      the name card and the four live cards on the front page
assets/js/family.js     the three live portraits
assets/js/cards.js      cards that open: rock details and photos
assets/js/house.js      the house and its six hours
assets/js/adopt.js      dressing a rock, the total and the papers
assets/js/models.js     3D shapes (made by the scripts, no need to edit)
assets/house            the room and its light, loaded only when needed
artwork-source/         the Python scripts that sculpt everything in Blender
```

### Artwork, fonts and library

The 3D artwork was made for this project with the scripts in `artwork-source`. Fonts are Bagel Fat One, Nunito and Gaegu, under the SIL Open Font License. three.js is under the MIT License. The licenses are next to the files.
