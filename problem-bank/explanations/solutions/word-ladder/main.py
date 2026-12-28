import sys
from collections import deque
from string import ascii_lowercase


#@ change
def changes(word, unused):
    """The unused words that differ from this word in one letter."""
    found = []
    for i in range(len(word)):
        for letter in ascii_lowercase:
            other = word[:i] + letter + word[i + 1:]
            if other in unused:
                found.append(other)
                unused.remove(other)
    return found
#@ -


def ladder_length(begin, end, unused):
    #@ start
    waiting = deque([(begin, 1)])
    unused.discard(begin)
    #@ take
    while waiting:
        word, count = waiting.popleft()
        #@ goal
        if word == end:
            return count
        #@ change
        for other in changes(word, unused):
            waiting.append((other, count + 1))
    #@ none
    return 0


#@ io
begin, end, _, *dictionary = sys.stdin.read().split()
print(ladder_length(begin, end, set(dictionary)))
