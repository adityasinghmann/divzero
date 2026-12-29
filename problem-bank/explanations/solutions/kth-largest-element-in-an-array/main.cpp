#include <functional>
#include <iostream>
#include <queue>
#include <vector>
using namespace std;

int kthLargest(const vector<int>& nums, int k) {
    //@ start
    priority_queue<int, vector<int>, greater<int>> heap;
    for (int x : nums) {
        //@ add
        heap.push(x);
        //@ drop
        if ((int)heap.size() > k) heap.pop();
    //@ -
    }
    //@ done
    return heap.top();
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
    int k;
    cin >> k;
    cout << kthLargest(nums, k) << "\n";
//@ -
}
