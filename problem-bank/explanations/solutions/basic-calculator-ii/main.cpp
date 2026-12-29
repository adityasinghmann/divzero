#include <cctype>
#include <iostream>
#include <numeric>
#include <string>
#include <vector>
using namespace std;

long long calculate(const string& expression) {
    //@ start
    vector<long long> terms;
    long long number = 0;
    char sign = '+';
    for (char c : expression + '+') {
        //@ digit
        if (isdigit(c)) {
            number = number * 10 + (c - '0');
        } else if (c != ' ') {
            //@ add
            if (sign == '+') terms.push_back(number);
            else if (sign == '-') terms.push_back(-number);
            //@ multiply
            else if (sign == '*') terms.back() *= number;
            else terms.back() /= number;
            //@ next
            sign = c;
            number = 0;
        //@ -
        }
    }
    //@ done
    return accumulate(terms.begin(), terms.end(), 0LL);
//@ -
}

int main() {
    //@ io
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    string expression;
    getline(cin, expression);
    while (!expression.empty() && expression.back() == '\r') expression.pop_back();
    cout << calculate(expression) << "\n";
//@ -
}
