import java.io.*;
import java.util.*;

public class Main {
    static class Node {
        int val;
        Node left, right;

        Node(int val) {
            this.val = val;
        }
    }

    static void invert(Node node) {
        //@ empty
        if (node == null) return;
        //@ swap
        Node left = node.left;
        node.left = node.right;
        node.right = left;
        //@ below
        invert(node.left);
        invert(node.right);
    //@ -
    }

    //@ io
    static Node readTree(BufferedReader in) throws IOException {
        int n = Integer.parseInt(in.readLine().trim());
        StringTokenizer tokens = new StringTokenizer(in.readLine());
        List<Node> parents = new ArrayList<>();
        for (int i = 0; i < n; i++) {
            String token = tokens.nextToken();
            Node node = token.equals("null") ? null : new Node(Integer.parseInt(token));
            if (i > 0) {
                Node parent = parents.get((i - 1) / 2);
                if (i % 2 == 1) parent.left = node;
                else parent.right = node;
            }
            if (node != null) parents.add(node);
        }
        return parents.get(0);
    }
    //@ -

    //@ io
    static void printTree(Node root) {
        StringBuilder line = new StringBuilder(), nulls = new StringBuilder();
        List<Node> row = new ArrayList<>();
        row.add(root);
        for (int i = 0; i < row.size(); i++) {
            Node node = row.get(i);
            if (node == null) {
                nulls.append("null ");
                continue;
            }
            line.append(nulls).append(node.val).append(" ");
            nulls.setLength(0);
            row.add(node.left);
            row.add(node.right);
        }
        System.out.println(root == null ? "EMPTY" : line);
    }
    //@ -

    public static void main(String[] args) throws Exception {
        //@ io
        BufferedReader in = new BufferedReader(new InputStreamReader(System.in));
        Node root = readTree(in);
        // A tree can be 10,000 levels deep. That needs a larger stack than usual.
        Runnable task = () -> invert(root);
        Thread thread = new Thread(null, task, "deep", 1 << 26);
        thread.start();
        thread.join();
        printTree(root);
    //@ -
    }
}
