import java.io.*;
import java.util.*;

public class Main {
    static boolean spell(char[][] board, String word, int k, int r, int c) {
        //@ fits
        if (r < 0 || r >= board.length || c < 0 || c >= board[0].length) return false;
        if (board[r][c] != word.charAt(k)) return false;
        //@ last
        if (k + 1 == word.length()) return true;
        //@ mark
        board[r][c] = '#';
        //@ around
        boolean found = spell(board, word, k + 1, r, c + 1)
                || spell(board, word, k + 1, r + 1, c)
                || spell(board, word, k + 1, r, c - 1)
                || spell(board, word, k + 1, r - 1, c);
        //@ undo
        board[r][c] = word.charAt(k);
        return found;
    //@ -
    }

    //@ rare
    static int often(char[][] board, char letter) {
        int times = 0;
        for (char[] row : board) {
            for (char cell : row) times += cell == letter ? 1 : 0;
        }
        return times;
    }
    //@ -

    static boolean exists(char[][] board, String word) {
        //@ rare
        char first = word.charAt(0), end = word.charAt(word.length() - 1);
        if (often(board, first) > often(board, end)) {
            word = new StringBuilder(word).reverse().toString();
        }
        //@ start
        for (int r = 0; r < board.length; r++) {
            for (int c = 0; c < board[0].length; c++) {
                if (spell(board, word, 0, r, c)) return true;
            }
        }
        //@ nowhere
        return false;
    //@ -
    }

    public static void main(String[] args) throws IOException {
        //@ io
        BufferedReader in = new BufferedReader(new InputStreamReader(System.in));
        int rows = Integer.parseInt(in.readLine().trim().split(" ")[0]);
        char[][] board = new char[rows][];
        for (int r = 0; r < rows; r++) board[r] = in.readLine().trim().toCharArray();
        System.out.println(exists(board, in.readLine().trim()));
    //@ -
    }
}
