import java.io.*;
import java.util.*;

public class Main {
    static void extend(int[] nums, int start, List<Integer> chosen,
                       List<List<Integer>> out) {
        //@ loop
        for (int i = start; i < nums.length; i++) {
            //@ skip
            if (i > start && nums[i] == nums[i - 1]) continue;
            //@ choose
            chosen.add(nums[i]);
            out.add(new ArrayList<>(chosen));
            //@ deeper
            extend(nums, i + 1, chosen, out);
            //@ undo
            chosen.remove(chosen.size() - 1);
        //@ -
        }
    }

    static List<List<Integer>> subsets(int[] nums) {
        //@ start
        Arrays.sort(nums);
        List<List<Integer>> out = new ArrayList<>();
        extend(nums, 0, new ArrayList<>(), out);
        return out;
    //@ -
    }

    public static void main(String[] args) throws IOException {
        //@ io
        BufferedReader in = new BufferedReader(new InputStreamReader(System.in));
        int n = Integer.parseInt(in.readLine().trim());
        StringTokenizer tokens = new StringTokenizer(in.readLine());
        int[] nums = new int[n];
        for (int i = 0; i < n; i++) nums[i] = Integer.parseInt(tokens.nextToken());
        StringBuilder out = new StringBuilder();
        for (List<Integer> line : subsets(nums)) {
            StringJoiner row = new StringJoiner(" ");
            for (int x : line) row.add(String.valueOf(x));
            out.append(row).append("\n");
        }
        System.out.print(out);
    //@ -
    }
}
