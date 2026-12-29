#include <functional>
#include <iomanip>
#include <iostream>
#include <queue>
#include <vector>
using namespace std;

vector<double> medians(const vector<int>& nums) {
    //@ start
    priority_queue<int> low;
    priority_queue<int, vector<int>, greater<int>> high;
    vector<double> out;
    for (int x : nums) {
        //@ sort
        low.push(x);
        high.push(low.top());
        low.pop();
        //@ balance
        if (high.size() > low.size()) {
            low.push(high.top());
            high.pop();
        }
        //@ median
        bool odd = low.size() > high.size();
        out.push_back(odd ? low.top() : (low.top() + high.top()) / 2.0);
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
    int n;
    cin >> n;
    vector<int> nums(n);
    for (int& x : nums) cin >> x;
    cout << fixed << setprecision(1);
    for (double x : medians(nums)) cout << x << "\n";
//@ -
}
