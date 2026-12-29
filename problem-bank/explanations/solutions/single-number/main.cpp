#include <iostream>
#include <vector>
using namespace std;

int single(const vector<int>& nums) {
    //@ start
    int all = 0;
    //@ flip
    for (int x : nums) all ^= x;
    //@ done
    return all;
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
    cout << single(nums) << "\n";
//@ -
}
