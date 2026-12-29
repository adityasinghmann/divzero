import java.io.*;
import java.util.*;

public class Main {
    static List<Integer> topK(int[] nums, int k) {
        //@ count
        Map<Integer, Integer> count = new HashMap<>();
        for (int x : nums) count.merge(x, 1, Integer::sum);
        //@ rank
        List<Integer> ranking = new ArrayList<>(count.keySet());
        ranking.sort((a, b) -> {
            int fewer = count.get(b) - count.get(a);
            return fewer != 0 ? fewer : Integer.compare(a, b);
        });
        //@ take
        return ranking.subList(0, k);
    //@ -
    }

    public static void main(String[] args) throws IOException {
        //@ io
        BufferedReader in = new BufferedReader(new InputStreamReader(System.in));
        int n = Integer.parseInt(in.readLine().trim());
        StringTokenizer tokens = new StringTokenizer(in.readLine());
        int[] nums = new int[n];
        for (int i = 0; i < n; i++) nums[i] = Integer.parseInt(tokens.nextToken());
        int k = Integer.parseInt(in.readLine().trim());
        StringBuilder out = new StringBuilder();
        for (int x : topK(nums, k)) out.append(x).append(" ");
        System.out.println(out);
    //@ -
    }
}
