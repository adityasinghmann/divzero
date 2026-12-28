#include <iostream>
#include <queue>
#include <vector>
using namespace std;

bool canFinish(int n, const vector<pair<int, int>>& rules) {
    //@ graph
    vector<vector<int>> opens(n);
    vector<int> missing(n, 0);
    for (auto [course, before] : rules) {
        opens[before].push_back(course);
        missing[course]++;
    }
    //@ ready
    queue<int> ready;
    for (int course = 0; course < n; course++) {
        if (missing[course] == 0) ready.push(course);
    }
    int done = 0;
    //@ take
    while (!ready.empty()) {
        int course = ready.front();
        ready.pop();
        done++;
        //@ open
        for (int later : opens[course]) {
            missing[later]--;
            if (missing[later] == 0) ready.push(later);
        }
    //@ -
    }
    //@ done
    return done == n;
//@ -
}

int main() {
    //@ io
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n, m;
    cin >> n >> m;
    vector<pair<int, int>> rules(m);
    for (auto& [a, b] : rules) cin >> a >> b;
    cout << (canFinish(n, rules) ? "true" : "false") << "\n";
//@ -
}
