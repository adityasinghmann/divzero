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

    static Node find(Node node, int p, int q) {
        //@ stop
        if (node == null || node.val == p || node.val == q) return node;
        //@ below
        Node left = find(node.left, p, q);
        Node right = find(node.right, p, q);
        //@ both
        if (left != null && right != null) return node;
        //@ up
        return left != null ? left : right;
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

    public static void main(String[] args) throws Exception {
        //@ io
        BufferedReader in = new BufferedReader(new InputStreamReader(System.in));
        Node root = readTree(in);
        int p = Integer.parseInt(in.readLine().trim());
        int q = Integer.parseInt(in.readLine().trim());
        // A tree can be 10,000 levels deep. That needs a larger stack than usual.
        Runnable task = () -> System.out.println(find(root, p, q).val);
        Thread thread = new Thread(null, task, "deep", 1 << 26);
        thread.start();
        thread.join();
    //@ -
    }
}
