#include <iostream>
#include <vector>
using namespace std;

bool contains(const vector<vector<int>>& matrix, int target) {
    //@ start
    int rows = matrix.size(), cols = matrix[0].size();
    int lo = 0, hi = rows * cols - 1;
    while (lo <= hi) {
        //@ middle
        int mid = (lo + hi) / 2;
        int value = matrix[mid / cols][mid % cols];
        if (value == target) return true;
        //@ cut
        if (value < target) lo = mid + 1;
        else hi = mid - 1;
    //@ -
    }
    //@ done
    return false;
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
    int target;
    cin >> target;
    cout << (contains(matrix, target) ? "true" : "false") << "\n";
//@ -
}
