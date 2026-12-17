# Wordle Text-Based Game

from pathlib import Path
import random
import os

WORDS_FILE = Path(__file__).parent / "sgb-words.txt"

os.system("cls" if os.name == "nt" else "clear")

guesses = 6
correctPosition = [False, False, False, False, False]
includedLetters = []
play = True

def grabWords():
    with open(WORDS_FILE, "r") as file:
        words = file.read().splitlines()
        return words
    
def getRandomWord(words):
    randomWord = random.choice(words)
    return randomWord

def introduceProgram():
    print("Welcome to Wordle!")
    print()
    print(f"You have {guesses} total guesses")
    print("If you get the word right, then you win.")
    print("If not then you lose.")
    print()

def printGuessesLeft(turn):
    print(f"You have {turn} {'turn' if turn == 1 else 'turns'} left.")

def askForWord(words):
    while True:
        print("What five-letter word would you like to guess?")
        guess = input().strip().lower()
        print()

        possibleGuess = checkIfPossibleGuess(guess, words)
        if possibleGuess:
            return guess

def checkIfPossibleGuess(guess, words):
    if not guess.isalpha():
        print("Please only enter letters")
        return False
    elif not len(guess) == 5:
        print("Please provide a guess which is five letters long")
        return False
    elif guess not in words:
        print("This is not a word")
        return False
    else:
        return True
    
def checkGuess(guess, wordToGet):
    if guess == wordToGet:
        return True
    else:
        return False
    
def checkLetterPosition(guess, wordToGet):
    global includedLetters
    for count, letter in enumerate(guess):
        if wordToGet[count] == letter:
            correctPosition[count] = True

    for letter in guess:
        if letter in wordToGet:
            includedLetters.append(letter)

    includedLetters = list(set(includedLetters))

    includedLetters.sort()

def printGuidedLetters(wordToGet):
    helpWord = ""
    for position, correct in enumerate(correctPosition):
        if correct:
            helpWord += wordToGet[position]
        else:
            helpWord += "_"

    print(helpWord)
    print(f"Your letters include {includedLetters}")

def printWinningMessage():
    print("CONGRATULATIONS! THAT IS THE CORRECT WORD!")

def printLosingMessage(wordToGet):
    print(f"You lose! The word was {wordToGet}.")

def playAgain():
    print("Would you like to play again (y/n)?")

    while True:
        choice = input()
        if choice.lower() == "y":
            return True
        elif choice.lower() == "n":
            return False
        else:
            print("Please enter y or n.")

def resetValues():
    global guesses, correctPosition, includedLetters
    guesses = 6
    correctPosition = [False, False, False, False, False]
    includedLetters = []

if __name__ == "__main__":
    while play:
        words = grabWords()
        wordToGet = getRandomWord(words)
        introduceProgram()

        for turn in range(guesses, 0, -1):
            printGuessesLeft(turn)
            guess = askForWord(words)
            isCorrect = checkGuess(guess, wordToGet)

            if isCorrect:
                printWinningMessage()
                break

            checkLetterPosition(guess, wordToGet)
            printGuidedLetters(wordToGet)
        else:
            printLosingMessage(wordToGet)

        play = playAgain()
        if play:
            resetValues()
            os.system("cls" if os.name == "nt" else "clear")
        else:
            print("Thanks for playing!")
