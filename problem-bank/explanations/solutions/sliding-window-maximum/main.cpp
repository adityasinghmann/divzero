#include <deque>
#include <iostream>
#include <vector>
using namespace std;

vector<int> maxima(const vector<int>& nums, int k) {
    //@ start
    deque<int> line;
    vector<int> out;
    for (int i = 0; i < (int)nums.size(); i++) {
        //@ expire
        if (!line.empty() && line.front() == i - k) line.pop_front();
        while (!line.empty() && nums[line.back()] <= nums[i]) {
            //@ weaker
            line.pop_back();
        //@ -
        }
        //@ join
        line.push_back(i);
        //@ report
        if (i >= k - 1) out.push_back(nums[line.front()]);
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
    int k;
    cin >> k;
    for (int x : maxima(nums, k)) cout << x << " ";
    cout << "\n";
//@ -
}
