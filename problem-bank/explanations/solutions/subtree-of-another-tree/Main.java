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

    static Map<List<Integer>, Integer> numbers = new HashMap<>();

    static int number(Node node) {
        //@ empty
        if (node == null) return 0;
        //@ below
        int left = number(node.left);
        int right = number(node.right);
        //@ give
        List<Integer> kind = List.of(node.val, left, right);
        numbers.putIfAbsent(kind, numbers.size() + 1);
        return numbers.get(kind);
    //@ -
    }

    static boolean isSubtree(Node root, Node sub) {
        //@ root
        number(root);
        //@ sub
        int known = numbers.size();
        number(sub);
        return numbers.size() == known;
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
        Node sub = readTree(in);
        // A tree can be 10,000 levels deep. That needs a larger stack than usual.
        Runnable task = () -> System.out.println(isSubtree(root, sub));
        Thread thread = new Thread(null, task, "deep", 1 << 26);
        thread.start();
        thread.join();
    //@ -
    }
}
