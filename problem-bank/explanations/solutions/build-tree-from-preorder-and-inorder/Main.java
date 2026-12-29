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

    static int[] preorder;
    static Map<Integer, Integer> place = new HashMap<>();
    static int next = 0;

    static Node build(int low, int high) {
        //@ empty
        if (low > high) return null;
        //@ root
        Node node = new Node(preorder[next++]);
        //@ split
        int middle = place.get(node.val);
        node.left = build(low, middle - 1);
        node.right = build(middle + 1, high);
        //@ up
        return node;
    //@ -
    }

    static Node rebuild(int[] inorder) {
        //@ start
        for (int i = 0; i < inorder.length; i++) place.put(inorder[i], i);
        //@ done
        return build(0, inorder.length - 1);
    //@ -
    }

    //@ io
    static int[] readArray(BufferedReader in) throws IOException {
        int n = Integer.parseInt(in.readLine().trim());
        StringTokenizer tokens = new StringTokenizer(in.readLine());
        int[] values = new int[n];
        for (int i = 0; i < n; i++) values[i] = Integer.parseInt(tokens.nextToken());
        return values;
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
        preorder = readArray(in);
        int[] inorder = readArray(in);
        // A tree can be 10,000 levels deep. That needs a larger stack than usual.
        Runnable task = () -> printTree(rebuild(inorder));
        Thread thread = new Thread(null, task, "deep", 1 << 26);
        thread.start();
        thread.join();
    //@ -
    }
}
