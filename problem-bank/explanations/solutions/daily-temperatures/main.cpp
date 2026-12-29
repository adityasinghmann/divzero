#include <iostream>
#include <vector>
using namespace std;

vector<int> waitingDays(const vector<int>& temperatures) {
    //@ start
    int n = temperatures.size();
    vector<int> wait(n, 0), stack;
    for (int i = 0; i < n; i++) {
        while (!stack.empty() && temperatures[stack.back()] < temperatures[i]) {
            //@ warmer
            int day = stack.back();
            stack.pop_back();
            wait[day] = i - day;
        //@ -
        }
        //@ push
        stack.push_back(i);
    //@ -
    }
    //@ done
    return wait;
//@ -
}

int main() {
    //@ io
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    cin >> n;
    vector<int> temperatures(n);
    for (int& x : temperatures) cin >> x;
    for (int x : waitingDays(temperatures)) cout << x << " ";
    cout << "\n";
//@ -
}
