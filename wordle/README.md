# Wordle

Wordle in two versions, one in a window and one in the terminal. You get six tries to guess a five-letter word.

## Running it

```bash
python3 wordle_window.py
```

Type your guess and press Enter. Letters in the right place turn green, and letters that are in the word but somewhere else turn yellow. This version needs Tkinter.

```bash
python3 wordle_terminal.py
```

This one shows the letters you have in the right place and lists every letter you've found so far.

Both pick from the 5,742 words in `sgb-words.txt`. The list is from Donald Knuth's Stanford GraphBase, with a few offensive words taken out.

## Ideas for later

- Window: an on-screen keyboard to click on.
- Terminal: green and yellow letters, like the real game.
