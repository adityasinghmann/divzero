#include <iostream>
#include <queue>
#include <string>
#include <vector>
using namespace std;

int shortestTime(const string& tasks, int n) {
    //@ start
    vector<int> count(26);
    for (char c : tasks) count[c - 'A']++;
    priority_queue<int> heap;
    for (int c : count) {
        if (c > 0) heap.push(c);
    }
    int time = 0;
    while (!heap.empty()) {
        //@ round
        vector<int> again;
        int ran = 0;
        while (ran <= n && !heap.empty()) {
            int left = heap.top() - 1;
            heap.pop();
            if (left > 0) again.push_back(left);
            ran++;
        }
        //@ back
        for (int left : again) heap.push(left);
        //@ time
        time += heap.empty() ? ran : n + 1;
    //@ -
    }
    //@ done
    return time;
//@ -
}

int main() {
    //@ io
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    string tasks;
    int n;
    cin >> tasks >> n;
    cout << shortestTime(tasks, n) << "\n";
//@ -
}
