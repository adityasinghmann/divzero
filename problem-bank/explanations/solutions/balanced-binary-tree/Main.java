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

    static int depth(Node node) {
        //@ empty
        if (node == null) return 0;
        //@ below
        int left = depth(node.left);
        int right = depth(node.right);
        //@ judge
        if (left == -1 || right == -1 || Math.abs(left - right) > 1) return -1;
        //@ up
        return 1 + Math.max(left, right);
    //@ -
    }

    static boolean balanced(Node root) {
        //@ done
        return depth(root) != -1;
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
        // A tree can be 10,000 levels deep. That needs a larger stack than usual.
        Runnable task = () -> System.out.println(balanced(root));
        Thread thread = new Thread(null, task, "deep", 1 << 26);
        thread.start();
        thread.join();
    //@ -
    }
}
