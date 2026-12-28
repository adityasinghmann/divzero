import java.io.*;
import java.util.*;

public class Main {
    //@ find
    static int find(int[] parent, int x) {
        while (parent[x] != x) {
            parent[x] = parent[parent[x]];
            x = parent[x];
        }
        return x;
    }
    //@ -

    static List<String> mergeAccounts(String[][] accounts) {
        //@ start
        int n = accounts.length;
        int[] parent = new int[n];
        for (int i = 0; i < n; i++) parent[i] = i;
        Map<String, Integer> owner = new HashMap<>();
        //@ each
        for (int i = 0; i < n; i++) {
            for (int k = 1; k < accounts[i].length; k++) {
                String handle = accounts[i][k];
                //@ join
                owner.putIfAbsent(handle, i);
                parent[find(parent, i)] = find(parent, owner.get(handle));
            //@ -
            }
        }
        //@ collect
        Map<Integer, Set<String>> groups = new HashMap<>();
        for (int i = 0; i < n; i++) {
            int root = find(parent, i);
            groups.putIfAbsent(root, new TreeSet<>());
            List<String> words = Arrays.asList(accounts[i]);
            groups.get(root).addAll(words.subList(1, words.size()));
        }
        //@ write
        List<String> lines = new ArrayList<>();
        for (int root : groups.keySet()) {
            lines.add(accounts[root][0] + " " + String.join(" ", groups.get(root)));
        }
        Collections.sort(lines);
        return lines;
    //@ -
    }

    public static void main(String[] args) throws IOException {
        //@ io
        BufferedReader in = new BufferedReader(new InputStreamReader(System.in));
        int n = Integer.parseInt(in.readLine().trim());
        String[][] accounts = new String[n][];
        for (int i = 0; i < n; i++) accounts[i] = in.readLine().trim().split(" ");
        System.out.println(String.join("\n", mergeAccounts(accounts)));
    //@ -
    }
}
