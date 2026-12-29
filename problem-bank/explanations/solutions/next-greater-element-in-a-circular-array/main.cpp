#include <iostream>
#include <vector>
using namespace std;

vector<int> nextGreater(const vector<int>& nums) {
    //@ start
    int n = nums.size();
    vector<int> answer(n, -1), stack;
    for (int step = 0; step < 2 * n; step++) {
        int i = step % n;
        while (!stack.empty() && nums[stack.back()] < nums[i]) {
            //@ larger
            answer[stack.back()] = nums[i];
            stack.pop_back();
        //@ -
        }
        //@ push
        if (step < n) stack.push_back(i);
    //@ -
    }
    //@ done
    return answer;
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
    for (int x : nextGreater(nums)) cout << x << " ";
    cout << "\n";
//@ -
}
