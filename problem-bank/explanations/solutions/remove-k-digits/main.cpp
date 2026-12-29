#include <iostream>
#include <string>
using namespace std;

string smallest(const string& num, int k) {
    //@ start
    string kept;
    for (char digit : num) {
        while (k > 0 && !kept.empty() && kept.back() > digit) {
            //@ drop
            kept.pop_back();
            k--;
        //@ -
        }
        //@ push
        kept.push_back(digit);
    //@ -
    }
    //@ cut
    kept.resize(kept.size() - k);
    //@ zeros
    size_t first = kept.find_first_not_of('0');
    return first == string::npos ? "0" : kept.substr(first);
//@ -
}

int main() {
    //@ io
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    string num;
    int k;
    cin >> num >> k;
    cout << smallest(num, k) << "\n";
//@ -
}
