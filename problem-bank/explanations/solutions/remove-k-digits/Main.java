import java.io.*;
import java.util.*;

public class Main {
    static String smallest(String num, int k) {
        //@ start
        StringBuilder kept = new StringBuilder();
        for (char digit : num.toCharArray()) {
            while (k > 0 && kept.length() > 0
                    && kept.charAt(kept.length() - 1) > digit) {
                //@ drop
                kept.setLength(kept.length() - 1);
                k--;
            //@ -
            }
            //@ push
            kept.append(digit);
        //@ -
        }
        //@ cut
        kept.setLength(kept.length() - k);
        //@ zeros
        int first = 0;
        while (first < kept.length() && kept.charAt(first) == '0') first++;
        return first == kept.length() ? "0" : kept.substring(first);
    //@ -
    }

    public static void main(String[] args) throws IOException {
        //@ io
        BufferedReader in = new BufferedReader(new InputStreamReader(System.in));
        String num = in.readLine().trim();
        int k = Integer.parseInt(in.readLine().trim());
        System.out.println(smallest(num, k));
    //@ -
    }
}
