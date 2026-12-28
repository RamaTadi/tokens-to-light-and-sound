# Episode 6: Darwin's Missing Page

Status: built, in `genetics/episode-06`. The final narration is in its `script.txt`; the draft below is older. Sources: "Episode 6" in `stories.md`.

**The one idea:** typos happen by chance; the world decides which ones are copied again. Darwin saw the choosing. Genetics later showed what is being chosen, and how it is passed on.

**On the word "prove":** the script says that genetics tested the idea and that it passed. That is how science earns trust, and it is stronger than a claim of proof. It also keeps two claims apart, because headlines mix them up:
1. Natural selection: useful typos become more common (moths, finches, mice, sickle cell).
2. Common ancestry: living things are relatives (the broken vitamin C recipe, chromosome 2).

## Placement: chapter 6, between "Superpowers and Broken Words" and "AI Reads the Book"

| Needed first | Already taught in |
|---|---|
| typo, harmless or harmful | Episode 4, `typos` |
| typos in egg or sperm are inherited | Episode 4, `germline` |
| Mendel: traits stay whole | Episode 4, `mendel` |
| jumping genes (the moth) | Episode 4, `jumping` |
| sickle cell and malaria | Episode 5, `sickle` |

It also prepares the AI episode, whose `species` scene says "Evolution has already done the experiment". Today nothing before that line explains it.

Placing it after Episode 4 would come before sickle cell, and would break the "superpowers" cliffhanger. Adding it inside an episode would make a 9 minute video about 18 minutes long.

New order: 1 Book, 2 Recipes, 3 Reader, 4 Typos, 5 Superpowers, **6 Darwin's Missing Page**, 7 AI Reads the Book, 8 Editing the Book.

### Changes to the existing episodes (all done)
- **Episode 5, end of `recap`**: replace everything from "But think about how these were found." with:
  > But one thing should puzzle you. The sickle cell typo can make people very ill. Yet it was passed on, generation after generation. Most other typos quietly vanish. So who decides which typos stay? Next time, a voyage, a finch, and a missing page.

  The wall of letters (`wall()`) moves to the new chapter's recap. New picture here: two typo tiles, one fading and one being copied.
- **Episode 3, `fold`**: the voice says "in episode six" and a label says "episode 6". Change both to "in a later episode", so that numbers never matter again.
- **AI and Editing episodes**: folders become `episode-07` and `episode-08` (rename the last one first); labels "Episode 6" and "Episode 7" go up by one. The AI episode's opening still follows on.
- **Film**: add the title to `TITLES` in `film/episode.py`; `merge.sh` tests for `seg_card7_00.mp4`, which becomes `seg_card8_00.mp4`. The full film is already 503 MB, at the shared folder's limit, so an eighth episode needs a smaller encode or two parts.
- **Text**: "seven" in `README.md` and `CLAUDE.md`; episode headings in `scenes.md` and `stories.md`.
- **Renders**: the new chapter, and Episodes 3, 5, 7 and 8. All of these are due a render in the new style anyway, so nothing extra is rendered if this goes in first.

## Draft narration (same format as `script.txt`)

# open
Here is a puzzle. Typos happen by chance. Nobody plans them. Yet a polar bear is white, and a cactus has spines, and both look perfectly designed for where they live. How can chance do that? It cannot, on its own. Something has to choose. Today we meet the man who worked out how the choosing works. And we find the page that was missing from his idea.
# voyage
In September eighteen thirty-five, a ship called the Beagle reached the Galápagos Islands. On board was a young naturalist, Charles Darwin. You may have heard that he looked at the finches, and understood everything at once. He did not. He mixed them up. He did not even label which island each finch came from. The mockingbirds puzzled him more, because they changed from island to island. Back in London, a bird expert, John Gould, looked at the collection. These were not just varieties, he said. Many were separate species. So why would neighbouring islands have their own kinds of bird?
# idea
Over the next few years, Darwin put four plain facts together. One. No two individuals are quite the same. Two. Many differences are passed on to the young. Three. More are born than can survive. Four. So those whose differences happen to help will, on average, leave more young. Now repeat that, for thousands of generations. The helpful differences pile up. He called it natural selection. Think of a sieve. Nobody shakes it on purpose. But what passes through is not random.
# wallace
Then he waited. For about twenty years, he collected evidence, and published almost nothing about it. In June eighteen fifty-eight, a letter arrived from the other side of the world. Another naturalist, Alfred Russel Wallace, had worked out the same idea. That July, papers by both men were read aloud at one meeting in London. Neither of them was in the room. The next year, Darwin published his book, On the Origin of Species.
# gap
But the book had a hole in it. How are differences passed on? Darwin was honest about it. The laws governing inheritance, he wrote, are quite unknown. And that was a real problem. Many people thought that parents blend, like two colours of paint. If so, one useful new difference would be mixed, and mixed again, until it was gone. The missing page was already being written, in a garden in Brno. Remember Mendel, and his peas? Traits do not blend. They stay whole. Mendel read Darwin's book. As far as anyone can tell, Darwin never read Mendel's paper. Only in the twentieth century were the two ideas joined.
# slots
So now we can test Darwin with genetics. First test. Does danger create the typo that is needed? Or was the typo already there? In nineteen forty-three, Salvador Luria was at a party, watching people play a slot machine. Mostly, nothing. Now and then, a jackpot. That gave him an idea. He grew many separate tubes of bacteria, and then gave each one a deadly virus. If the virus caused the resistance, every tube should have about the same number of survivors. They did not. Most had few, or none. A few had a jackpot. So in those tubes, the lucky typo had happened early, before the virus ever arrived. The danger did not write the typo. It only chose.
# moth
Second test. Can we find the actual typo? In England, the peppered moth was pale, like the bark it rests on. Then factories covered the trees with soot. In eighteen forty-eight, a black one was recorded in Manchester. On dark bark, birds missed the black moths, and ate the pale ones. Soon, the black ones took over. In twenty sixteen, scientists found the cause. It was one of the jumping pieces we met before. It had landed in a gene called cortex, in around eighteen nineteen, by their estimate. Then the air was cleaned. The bark turned pale again. In a six-year test, birds now ate more of the black ones, and the black moth became rare. Same typo. Different world. Opposite result.
# finch
Third test. Can we watch it happen? On a small Galápagos island, Peter and Rosemary Grant measured finches, year after year, for forty years. In two thousand and four, the rain stopped. Food ran short. A bigger species was already eating the large seeds. So among the medium finches, those with big beaks starved more often. About four in five of all the medium finches died. And the average beak became smaller. Then the team read the DNA. One gene, called HMGA2, comes in two main spellings. One goes with larger beaks, and one with smaller. After the drought, the small-beak spelling was more common. No bird had changed its beak. The mix of birds had changed. That is evolution. The spellings in a population shift, over generations.
# mouse
Fourth test. If selection is real, it should find an answer more than once. In the deserts of the American south-west, small mice live on pale rock. Their fur is pale too. But here and there, old lava has made the ground black. And there, the mice are dark. On one lava flow, the dark colour goes with changes in a single gene. On another, hundreds of kilometres away, the mice are just as dark. But they do not have those changes. Theirs must lie somewhere else in the book. The same problem, solved twice, with different typos.
# balance
And what about people? Now the sickle cell puzzle makes sense. With two copies, it causes a serious disease. With one copy, it protects against severe malaria. So where malaria is common, the typo is kept. Where there is no malaria, that advantage is gone. So there is no such thing as a good gene, everywhere and for ever. The fittest does not mean the strongest. It means the best fit, for this place, at this time.
# luck
Now, a warning. Not every change is chosen. Some spellings become common by pure luck. Imagine a handful of beads from a big jar. A small handful can easily have too many blues. That is called genetic drift, and it explains a lot of the differences in DNA. And evolution has no plan. It is not a ladder, with us at the top. It is a tree, and every living thing is the tip of a branch.
# family
A tree. That was Darwin's other great claim. All living things are relatives. Genetics can test that, too. If a printer copies a page with a mistake in it, every later copy has the same mistake. Most animals can make their own vitamin C. We cannot. We still have the recipe, but it is broken. And in apes and monkeys, the same recipe is broken as well. The simplest explanation is one old break, in a shared ancestor, copied ever since. Here is another. Chimpanzees have twenty-four pairs of chromosomes. We have twenty-three. So where did one go? Look inside our chromosome two. In the middle, there are two end pieces, joined head to head. Two chapters, bound into one. We did not come from chimpanzees. We are cousins. We share an ancestor, who lived around six million years ago.
# recap
Let us put it together. Typos happen by chance. Selection chooses, without a plan. Drift is luck. And shared typos show who is related. In science, an idea earns trust by passing tests that it could have failed. Darwin did not know about DNA. When it was finally read, it could have proved him wrong. Instead, it filled in his missing page. Now a made-up headline. Superbugs learn to beat our best antibiotic. You can decode that. Learn is the wrong word. A few bacteria already had a helpful typo, or picked up a page from a neighbour. The drug killed the rest. And beat means the survivors multiplied. That is natural selection, in a hospital. So every living thing carries the results of a very long experiment. To read them, you would have to compare the books of thousands of species, letter by letter. The human one alone has about three billion letters. No person could ever do that. So who, or what, could? Next time, we meet the new reader.

## Shots (Keeper's Miniature)

"New" means that it has to be built. Everything else exists in `common/`.

| Scene | Idea | Subject and place | Light and move | Parts |
|---|---|---|---|---|
| open | chance needs a chooser | a felt polar bear and a clay cactus on two small stands, letter beads raining between them | key from upper left; slow push in | new: bear, cactus |
| voyage **HERO** | no eureka, a muddle | cabin of a wooden ship: desk, lantern, porthole with sea, a tray of felt finches with blank paper tags, a young naturalist scratching his head | lantern against cool porthole light; drift across the tray, then a map with island after island | new: cabin, bird, islands |
| idea | four facts | four stitched panels, one per fact, then a turned wooden sieve with coloured beads falling through | felt cloth; beads fall in time with "sieve" | new: sieve |
| wallace | two people, one idea | split table: an English study and a bamboo hut, a letter travels along a cord; then two papers on a lectern in front of two empty chairs | warm left, green shade right; follow the letter | `person`, `bench`; new: hut |
| gap | paint against peas | two clay paint pots mix to a dull colour; beside them pea flowers stay violet and white; a book with an empty, dashed page | felt cloth; push to the empty page, a pea flower settles on it | `flower`, `open_book` |
| slots | the typo came first | a brass and walnut slot machine, then racks of glass tubes with uneven beads | party lamps; machine dissolves into the rack, same layout | new: slot machine; `_flask` |
| moth **HERO** | same typo, opposite result | felt moths on birch bark, a small town with chimneys behind; bark darkens with soot, then clears; a bird passes | morning sun, then smoky amber, then clear; camera stays still so that the change is the event | new: moth, bark, chimneys; `bird` |
| finch | the mix changes, not the bird | a dry island tabletop, large and small seeds, a row of finches with true-to-size beaks; some fade; a bar of two bead colours shifts | hard, high sun; slow slide along the row | `bird` with a beak size setting |
| mouse | one answer, two routes | two trays, pale sand and black lava, a knitted mouse on each; two books open at different pages | low desert sun; lift from the first flow to the second | new: mouse, lava |
| balance | good depends on where | a brass balance with a sickle cell and a mosquito; the pan tips as the ground changes | nursery light; tilt on "gone" | `rbc`; new: balance, mosquito |
| luck | drift, and no ladder | a jar of beads and two hands with small handfuls; a ladder unfolds into a branching yarn tree | felt cloth; pull back to show the whole tree | new: yarn tree |
| family **HERO** | shared mistakes, shared parent | the yarn tree in a tall hall with lamps at the tips; a page with the same ink blot on every human, ape and monkey copy; then two chromosomes join end to end | lamps climb the tree; end close on the join | `library` hall, `xchrom` |
| recap | terms, headline, question | glossary, headline cards, then the wall of letters from Episode 5 | as in the other episodes | `glossary`, `news`, `decode`, `wall()` |

### Get right
- Darwin at the Galápagos was 26 and beardless. Generic figure, no likeness; the name is text. Same for Wallace, Gould, Luria and the Grants.
- Finches: change the numbers in the row, never the beak of one bird. Moths: one colour each for life; the bark changes.
- The tree has no top species. Humans sit at the tip of an ordinary branch, beside chimpanzees, not at the end of a queue.
- The join in chromosome two sits near its middle, not at an end. The yarn tree is an illustration, not a data figure; the DNA letters shown are made up.
- Sickle cell and malaria: use the map and the balance only. Allison's 1954 study also infected volunteers and has no record of informed consent, so do not present it as a simple hero story.
