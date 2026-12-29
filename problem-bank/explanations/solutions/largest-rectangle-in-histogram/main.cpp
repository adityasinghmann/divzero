#include <algorithm>
#include <iostream>
#include <vector>
using namespace std;

long long largestRectangle(vector<int> heights) {
    //@ start
    heights.push_back(0);
    vector<int> stack;
    long long best = 0;
    for (int i = 0; i < (int)heights.size(); i++) {
        while (!stack.empty() && heights[stack.back()] >= heights[i]) {
            //@ close
            long long height = heights[stack.back()];
            stack.pop_back();
            int left = stack.empty() ? 0 : stack.back() + 1;
            best = max(best, height * (i - left));
        //@ -
        }
        //@ push
        stack.push_back(i);
    //@ -
    }
    //@ done
    return best;
//@ -
}

int main() {
    //@ io
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    cin >> n;
    vector<int> heights(n);
    for (int& x : heights) cin >> x;
    cout << largestRectangle(heights) << "\n";
//@ -
}
