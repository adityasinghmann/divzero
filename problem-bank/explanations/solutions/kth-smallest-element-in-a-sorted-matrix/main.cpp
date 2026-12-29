#include <iostream>
#include <vector>
using namespace std;

int countUpTo(const vector<vector<int>>& matrix, long long limit) {
    //@ stairs
    int n = matrix.size(), count = 0;
    int c = n - 1;
    for (int r = 0; r < n; r++) {
        while (c >= 0 && matrix[r][c] > limit) c--;
        count += c + 1;
    }
    return count;
//@ -
}

long long kthSmallest(const vector<vector<int>>& matrix, int k) {
    //@ start
    long long lo = matrix[0][0], hi = matrix.back().back();
    while (lo < hi) {
        //@ middle
        long long mid = lo + (hi - lo) / 2;
        int count = countUpTo(matrix, mid);
        //@ cut
        if (count >= k) hi = mid;
        else lo = mid + 1;
    //@ -
    }
    //@ done
    return lo;
//@ -
}

int main() {
    //@ io
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int rows, cols;
    cin >> rows >> cols;
    vector<vector<int>> matrix(rows, vector<int>(cols));
    for (auto& row : matrix) {
        for (int& cell : row) cin >> cell;
    }
    int k;
    cin >> k;
    cout << kthSmallest(matrix, k) << "\n";
//@ -
}
