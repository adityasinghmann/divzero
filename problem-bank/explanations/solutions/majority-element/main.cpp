#include <iostream>
#include <vector>
using namespace std;

int majority(const vector<int>& nums) {
    //@ start
    int leader = 0, votes = 0;
    for (int x : nums) {
        //@ empty
        if (votes == 0) leader = x;
        //@ vote
        votes += x == leader ? 1 : -1;
    //@ -
    }
    //@ done
    return leader;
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
    cout << majority(nums) << "\n";
//@ -
}
