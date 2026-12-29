#include <iostream>
#include <vector>
using namespace std;

struct Update {
    int left, right, value;
};

vector<int> finalArray(int n, const vector<Update>& updates) {
    //@ start
    vector<int> change(n + 1, 0);
    //@ mark
    for (auto [left, right, value] : updates) {
        change[left] += value;
        change[right + 1] -= value;
    }
    //@ add
    vector<int> out;
    int height = 0;
    for (int i = 0; i < n; i++) {
        height += change[i];
        out.push_back(height);
    }
    //@ done
    return out;
//@ -
}

int main() {
    //@ io
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n, m;
    cin >> n >> m;
    vector<Update> updates(m);
    for (auto& [left, right, value] : updates) cin >> left >> right >> value;
    for (int x : finalArray(n, updates)) cout << x << " ";
    cout << "\n";
//@ -
}
