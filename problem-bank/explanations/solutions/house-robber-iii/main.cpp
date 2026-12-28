#include <algorithm>
#include <iostream>
#include <string>
#include <vector>
using namespace std;

int rob(const vector<int>& money, const vector<int>& left, const vector<int>& right) {
    //@ start
    int n = money.size();
    vector<int> take(n + 1, 0), leave(n + 1, 0);
    //@ loop
    for (int i = n - 1; i >= 0; i--) {
        int l = left[i], r = right[i];
        //@ take
        take[i] = money[i] + leave[l] + leave[r];
        //@ leave
        leave[i] = max(take[l], leave[l]) + max(take[r], leave[r]);
    //@ -
    }
    //@ done
    return max(take[0], leave[0]);
//@ -
}

int main() {
    //@ io
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int count;
    cin >> count;
    vector<string> tokens(count);
    for (string& token : tokens) cin >> token;
    // Houses are numbered in level order. The number n stands for a missing child.
    int n = count - (int)std::count(tokens.begin(), tokens.end(), "null");
    vector<int> money, left(n, n), right(n, n);
    int child = 0;
    for (int t = 0; t < count; t++) {
        int parent = (t - 1) / 2;
        if (tokens[t] != "null") {
            money.push_back(stoi(tokens[t]));
            if (t > 0) (t % 2 == 1 ? left : right)[parent] = child;
            child++;
        }
    }
    cout << rob(money, left, right) << "\n";
//@ -
}
