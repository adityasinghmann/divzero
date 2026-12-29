#include <cctype>
#include <iostream>
#include <string>
#include <vector>
using namespace std;

int evaluate(const vector<string>& tokens) {
    //@ start
    vector<int> stack;
    for (const string& token : tokens) {
        //@ number
        if (token.size() > 1 || isdigit(token[0])) {
            stack.push_back(stoi(token));
        } else {
            //@ operands
            int b = stack.back();
            stack.pop_back();
            int a = stack.back();
            stack.pop_back();
            //@ compute
            if (token == "+") stack.push_back(a + b);
            else if (token == "-") stack.push_back(a - b);
            else if (token == "*") stack.push_back(a * b);
            else stack.push_back(a / b);
        //@ -
        }
    }
    //@ done
    return stack[0];
//@ -
}

int main() {
    //@ io
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    vector<string> tokens;
    for (string token; cin >> token;) tokens.push_back(token);
    cout << evaluate(tokens) << "\n";
//@ -
}
