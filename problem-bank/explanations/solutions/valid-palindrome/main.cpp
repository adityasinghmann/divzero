#include <cctype>
#include <iostream>
#include <string>
using namespace std;

bool isPalindrome(const string& text) {
    //@ init
    int left = 0, right = (int)text.size() - 1;
    //@ loop
    while (left < right) {
        //@ skip-left
        if (!isalnum((unsigned char)text[left])) {
            left++;
        //@ skip-right
        } else if (!isalnum((unsigned char)text[right])) {
            right--;
        //@ mismatch
        } else if (tolower(text[left]) != tolower(text[right])) {
            return false;
        //@ match
        } else {
            left++;
            right--;
        }
    //@ -
    }
    //@ done
    return true;
//@ -
}

int main() {
    //@ io
    string text;
    getline(cin, text);
    cout << (isPalindrome(text) ? "true" : "false") << "\n";
//@ -
}
