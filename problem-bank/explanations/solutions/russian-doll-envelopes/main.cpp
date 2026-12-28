#include <algorithm>
#include <iostream>
#include <string>
#include <vector>
using namespace std;

int nested(vector<pair<int, int>> envelopes) {
    //@ sort
    sort(envelopes.begin(), envelopes.end(), [](const auto& a, const auto& b) {
        return a.first != b.first ? a.first < b.first : a.second > b.second;
    });
    //@ start
    vector<int> tails;
    //@ loop
    for (const auto& envelope : envelopes) {
        int h = envelope.second;
        //@ find
        int spot = lower_bound(tails.begin(), tails.end(), h) - tails.begin();
        //@ extend
        if (spot == (int)tails.size()) {
            tails.push_back(h);
        //@ improve
        } else {
            tails[spot] = h;
        }
    //@ -
    }
    //@ done
    return tails.size();
//@ -
}

int main() {
    //@ io
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    cin >> n;
    vector<pair<int, int>> envelopes(n);
    for (auto& e : envelopes) cin >> e.first >> e.second;
    cout << nested(envelopes) << "\n";
//@ -
}
