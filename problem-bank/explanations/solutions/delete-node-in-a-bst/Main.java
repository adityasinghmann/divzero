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

    static Node erase(Node node, int key) {
        //@ missing
        if (node == null) return null;
        //@ search
        if (key < node.val) {
            node.left = erase(node.left, key);
        } else if (key > node.val) {
            node.right = erase(node.right, key);
        //@ simple
        } else if (node.left == null || node.right == null) {
            return node.left != null ? node.left : node.right;
        //@ successor
        } else {
            Node next = node.right;
            while (next.left != null) next = next.left;
            node.val = next.val;
            //@ again
            node.right = erase(node.right, next.val);
        }
        //@ up
        return node;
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
        int key = Integer.parseInt(in.readLine().trim());
        // A tree can be 10,000 levels deep. That needs a larger stack than usual.
        Runnable task = () -> printTree(erase(root, key));
        Thread thread = new Thread(null, task, "deep", 1 << 26);
        thread.start();
        thread.join();
    //@ -
    }
}
