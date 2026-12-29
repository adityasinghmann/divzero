import java.io.*;
import java.util.*;

public class Main {
    static class Node {
        Map<Character, Node> children = new HashMap<>();
        String word;  // the word that ends here, if any
    }

    static void walk(char[][] board, Node node, int r, int c, List<String> found) {
        //@ fits
        if (r < 0 || r >= board.length || c < 0 || c >= board[0].length) return;
        char letter = board[r][c];
        Node child = node.children.get(letter);
        if (child == null) return;
        //@ word
        if (child.word != null) {
            found.add(child.word);
            child.word = null;
        }
        //@ mark
        board[r][c] = '#';
        //@ around
        walk(board, child, r, c + 1, found);
        walk(board, child, r + 1, c, found);
        walk(board, child, r, c - 1, found);
        walk(board, child, r - 1, c, found);
        //@ undo
        board[r][c] = letter;
        //@ prune
        if (child.children.isEmpty()) node.children.remove(letter);
    //@ -
    }

    static List<String> spelled(char[][] board, String[] words) {
        //@ build
        Node root = new Node();
        for (String word : words) {
            Node node = root;
            for (char c : word.toCharArray()) {
                node = node.children.computeIfAbsent(c, letter -> new Node());
            }
            node.word = word;
        }
        //@ start
        List<String> found = new ArrayList<>();
        for (int r = 0; r < board.length; r++) {
            for (int c = 0; c < board[0].length; c++) walk(board, root, r, c, found);
        }
        //@ done
        Collections.sort(found);
        return found;
    //@ -
    }

    public static void main(String[] args) throws IOException {
        //@ io
        BufferedReader in = new BufferedReader(new InputStreamReader(System.in));
        int rows = Integer.parseInt(in.readLine().trim().split(" ")[0]);
        char[][] board = new char[rows][];
        for (int r = 0; r < rows; r++) board[r] = in.readLine().trim().toCharArray();
        String[] words = new String[Integer.parseInt(in.readLine().trim())];
        for (int i = 0; i < words.length; i++) words[i] = in.readLine().trim();
        List<String> found = spelled(board, words);
        System.out.println(found.isEmpty() ? "EMPTY" : String.join("\n", found));
    //@ -
    }
}
