#include <iostream>
#include <queue>
#include <string>
#include <unordered_set>
using namespace std;

int ladderLength(const string& begin, const string& end, unordered_set<string> unused) {
    //@ start
    queue<pair<string, int>> waiting;
    waiting.push({begin, 1});
    unused.erase(begin);
    //@ take
    while (!waiting.empty()) {
        auto [word, count] = waiting.front();
        waiting.pop();
        //@ goal
        if (word == end) return count;
        //@ change
        for (size_t i = 0; i < word.size(); i++) {
            string other = word;
            for (char letter = 'a'; letter <= 'z'; letter++) {
                other[i] = letter;
                if (unused.erase(other)) waiting.push({other, count + 1});
            }
        }
    //@ -
    }
    //@ none
    return 0;
//@ -
}

int main() {
    //@ io
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    string begin, end, word;
    int n;
    cin >> begin >> end >> n;
    unordered_set<string> dictionary;
    while (cin >> word) dictionary.insert(word);
    cout << ladderLength(begin, end, dictionary) << "\n";
//@ -
}
