import java.io.*;
import java.util.*;

public class Main {
    static String possible(char[][] board, int r, int c) {
        //@ digits
        StringBuilder left = new StringBuilder();
        for (char digit = '1'; digit <= '9'; digit++) {
            boolean free = true;
            for (int k = 0; k < 9; k++) {
                char box = board[r / 3 * 3 + k / 3][c / 3 * 3 + k % 3];
                if (board[r][k] == digit || board[k][c] == digit) free = false;
                if (box == digit) free = false;
            }
            if (free) left.append(digit);
        }
        return left.toString();
    //@ -
    }

    static boolean solve(char[][] board) {
        //@ pick
        int row = -1, col = -1;
        String fewest = "123456789+";
        for (int r = 0; r < 9; r++) {
            for (int c = 0; c < 9; c++) {
                if (board[r][c] != '.') continue;
                String digits = possible(board, r, c);
                if (digits.length() < fewest.length()) {
                    row = r;
                    col = c;
                    fewest = digits;
                }
            }
        }
        //@ full
        if (row < 0) return true;
        for (char digit : fewest.toCharArray()) {
            //@ choose
            board[row][col] = digit;
            //@ deeper
            if (solve(board)) return true;
            //@ undo
            board[row][col] = '.';
        //@ -
        }
        //@ stuck
        return false;
    //@ -
    }

    public static void main(String[] args) throws IOException {
        //@ io
        BufferedReader in = new BufferedReader(new InputStreamReader(System.in));
        int rows = Integer.parseInt(in.readLine().trim().split(" ")[0]);
        char[][] board = new char[rows][];
        for (int r = 0; r < rows; r++) board[r] = in.readLine().trim().toCharArray();
        solve(board);
        for (char[] row : board) System.out.println(new String(row));
    //@ -
    }
}
