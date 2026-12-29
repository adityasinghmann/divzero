#include <algorithm>
#include <iostream>
#include <string>
#include <vector>
using namespace std;

vector<int> pieces(const string& s) {
    //@ last
    vector<int> last(26);
    for (int i = 0; i < (int)s.size(); i++) last[s[i] - 'a'] = i;
    //@ start
    vector<int> out;
    int start = 0, end = 0;
    for (int i = 0; i < (int)s.size(); i++) {
        //@ reach
        end = max(end, last[s[i] - 'a']);
        //@ cut
        if (i == end) {
            out.push_back(i - start + 1);
            start = i + 1;
        }
    //@ -
    }
    //@ done
    return out;
//@ -
}

int main() {
    //@ io
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    string s;
    cin >> s;
    for (int length : pieces(s)) cout << length << " ";
    cout << "\n";
//@ -
}
