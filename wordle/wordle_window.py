import tkinter as tk
from tkinter import messagebox
from pathlib import Path
import random
import sys

WORDS_FILE = Path(__file__).parent / "sgb-words.txt"

class Wordle():
    def __init__(self):

        self.listOfWords = self.grabAllWords()
        self.wordleList = []
        self.resetGame()

        self.root = tk.Tk()
        self.root.title("Big C Wordle")

        self.createFrame()

        self.root.bind("<Key>", self.keyPress)
        self.root.bind("<Return>", self.checkWord)
        self.root.bind("<BackSpace>", self.goBack)

        self.root.mainloop()

    def grabAllWords(self):
        with open(WORDS_FILE, "r") as file:
            return file.read().splitlines()

    def resetGame(self):
        self.word = random.choice(self.listOfWords)
        self.rowAmountToAdd = 0
        self.rowWord = ""

        for label in self.wordleList:
            label.config(text="", bg="white")

    def createFrame(self):
        gameFrame = tk.Frame(self.root, borderwidth=1, relief="solid")
        gameFrame.grid(row=0, column=1, sticky="W")
        for row in range(6):
            for col in range(5):
                letterLabel = tk.Label(gameFrame, text="", font=("Times New Roman", 30, "bold"), width=2, height=1, borderwidth=2, relief="solid", padx=2, pady=2, bg="white", fg="black")
                letterLabel.grid(row=row, column=col, sticky="w", padx=5, pady=5)
                self.wordleList.append(letterLabel)

    def keyPress(self, event):
        if event.char.isalpha():
            self.insertLetter(event.char.lower())

    def insertLetter(self, letter):
        if len(self.rowWord) < 5:
            self.wordleList[len(self.rowWord) + self.rowAmountToAdd].config(text=letter.upper())
            self.rowWord += letter

    def checkWord(self, event):
        if len(self.rowWord) < 5:
            messagebox.showinfo("Too short", "This word is too short.")
        elif self.rowWord not in self.listOfWords:
            messagebox.showinfo("Not a word", "This is not a word. Please try again.")
        else:
            self.checkEachLetter()
            if self.rowWord == self.word:
                self.showWinningMessage()
            else:
                self.rowAmountToAdd += 5
                self.rowWord = ""

        if self.rowAmountToAdd == 30:
            self.showLosingMessage()

    def checkEachLetter(self):
        labels = self.wordleList[self.rowAmountToAdd:self.rowAmountToAdd + 5]
        lettersLeft = list(self.word)

        # Green letters go first, so a letter is never coloured in more times than it's in the word
        for i in range(5):
            if self.rowWord[i] == self.word[i]:
                labels[i].config(bg="green")
                lettersLeft.remove(self.rowWord[i])

        for i in range(5):
            if self.rowWord[i] != self.word[i] and self.rowWord[i] in lettersLeft:
                labels[i].config(bg="yellow")
                lettersLeft.remove(self.rowWord[i])

    def goBack(self, event):
        self.rowWord = self.rowWord[:-1]
        self.wordleList[len(self.rowWord) + self.rowAmountToAdd].config(text="")

    def showWinningMessage(self):
        messagebox.showinfo("Winner", "Congratulations! You win!")
        reset = messagebox.askyesno("Play again", "Would you like to play again?")
        if reset:
            self.resetGame()
        else:
            sys.exit()

    def showLosingMessage(self):
        messagebox.showinfo("Loser", f"You lose! You suck! yeah.\nThe word was {self.word}")
        reset = messagebox.askyesno("Play again", "Would you like to play again?")
        if reset:
            self.resetGame()
        else:
            sys.exit()

if __name__ == "__main__":
    Wordle()
