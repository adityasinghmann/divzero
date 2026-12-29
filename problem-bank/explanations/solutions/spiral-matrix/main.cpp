#include <iostream>
#include <vector>
using namespace std;

vector<int> spiral(const vector<vector<int>>& matrix) {
    //@ start
    int top = 0, bottom = matrix.size() - 1;
    int left = 0, right = matrix[0].size() - 1;
    vector<int> out;
    while (top <= bottom && left <= right) {
        //@ east
        for (int c = left; c <= right; c++) out.push_back(matrix[top][c]);
        top++;
        //@ south
        for (int r = top; r <= bottom; r++) out.push_back(matrix[r][right]);
        right--;
        //@ stop
        if (top > bottom || left > right) break;
        //@ west
        for (int c = right; c >= left; c--) out.push_back(matrix[bottom][c]);
        bottom--;
        //@ north
        for (int r = bottom; r >= top; r--) out.push_back(matrix[r][left]);
        left++;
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
    int rows, cols;
    cin >> rows >> cols;
    vector<vector<int>> matrix(rows, vector<int>(cols));
    for (auto& row : matrix) {
        for (int& cell : row) cin >> cell;
    }
    for (int x : spiral(matrix)) cout << x << " ";
    cout << "\n";
//@ -
}
