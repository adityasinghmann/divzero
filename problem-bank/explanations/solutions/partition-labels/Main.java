import java.io.*;
import java.util.*;

public class Main {
    static List<Integer> pieces(String s) {
        //@ last
        int[] last = new int[26];
        for (int i = 0; i < s.length(); i++) last[s.charAt(i) - 'a'] = i;
        //@ start
        List<Integer> out = new ArrayList<>();
        int start = 0, end = 0;
        for (int i = 0; i < s.length(); i++) {
            //@ reach
            end = Math.max(end, last[s.charAt(i) - 'a']);
            //@ cut
            if (i == end) {
                out.add(i - start + 1);
                start = i + 1;
            }
        //@ -
        }
        //@ done
        return out;
    //@ -
    }

    public static void main(String[] args) throws IOException {
        //@ io
        BufferedReader in = new BufferedReader(new InputStreamReader(System.in));
        StringBuilder out = new StringBuilder();
        for (int length : pieces(in.readLine().trim())) out.append(length).append(" ");
        System.out.println(out);
    //@ -
    }
}
