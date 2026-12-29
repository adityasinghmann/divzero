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

    static Map<Long, Integer> seen = new HashMap<>();

    static int count(Node node, long sum, int target) {
        //@ empty
        if (node == null) return 0;
        //@ look
        sum += node.val;
        int total = seen.getOrDefault(sum - target, 0);
        //@ enter
        seen.merge(sum, 1, Integer::sum);
        //@ below
        total += count(node.left, sum, target);
        total += count(node.right, sum, target);
        //@ leave
        seen.merge(sum, -1, Integer::sum);
        return total;
    //@ -
    }

    static int paths(Node root, int target) {
        //@ start
        seen.put(0L, 1);
        //@ done
        return count(root, 0, target);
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
        int target = Integer.parseInt(in.readLine().trim());
        // A tree can be 10,000 levels deep. That needs a larger stack than usual.
        Runnable task = () -> System.out.println(paths(root, target));
        Thread thread = new Thread(null, task, "deep", 1 << 26);
        thread.start();
        thread.join();
    //@ -
    }
}
